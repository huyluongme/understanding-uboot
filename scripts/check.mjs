#!/usr/bin/env node
// Content checks for the handbook. Run with `npm run check`.
//
//  1. Every `uboot:path#Lx[-y]` link points to a file that exists at the pinned
//     U-Boot version, and the line numbers are inside the file.   (error)
//  2. Posts whose `uboot_version` differs from UBOOT_VERSION.      (warning: needs review)
//  3. Translations: Vietnamese pages without an English page (error),
//     English pages not yet translated, and Vietnamese pages older than
//     their English page (warnings).
//  4. Style, with Vale and the rules in .vale/styles: findings on pages being
//     edited are listed (a Vale error fails the check), other pages get a summary.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const DOCS = join(ROOT, 'src/content/docs');
const UBOOT = join(ROOT, 'u-boot');
const VERSION = readFileSync(join(ROOT, 'UBOOT_VERSION'), 'utf8').trim();

const errors = [];
const warnings = [];

function walk(dir) {
	return readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
		const p = join(dir, e.name);
		return e.isDirectory() ? walk(p) : /\.mdx?$/.test(e.name) ? [p] : [];
	});
}

function git(args, cwd = ROOT) {
	try {
		return execFileSync('git', args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] });
	} catch {
		return null;
	}
}

const files = walk(DOCS);

// --- 1 & 2: source links and versions -------------------------------------
const haveUboot = existsSync(join(UBOOT, '.git'));
if (!haveUboot) {
	warnings.push('u-boot/ not found: source links not checked (run scripts/setup-uboot.sh)');
} else {
	const at = git(['describe', '--tags', '--exact-match'], UBOOT)?.trim();
	if (at !== VERSION) warnings.push(`u-boot/ is checked out at ${at ?? 'an untagged commit'}, expected ${VERSION}`);
}

const lineCount = new Map(); // path -> number of lines, or -1 if missing
function linesOf(path) {
	if (!lineCount.has(path)) {
		const blob = git(['cat-file', '-p', `${VERSION}:${path}`], UBOOT);
		lineCount.set(path, blob === null ? -1 : blob.split('\n').length - (blob.endsWith('\n') ? 1 : 0));
	}
	return lineCount.get(path);
}

const LINK = /uboot:([^\s)#"'>]+)(?:#L(\d+)(?:-L?(\d+))?)?/g;
let linkTotal = 0;

for (const file of files) {
	const rel = relative(ROOT, file);
	const text = readFileSync(file, 'utf8');

	const fm = text.match(/^---\n([\s\S]*?)\n---/);
	const v = fm?.[1].match(/^uboot_version:\s*["']?([^"'\s]+)/m)?.[1];
	if (v && v !== VERSION) warnings.push(`${rel}: written for ${v}, pinned version is ${VERSION} (review the post)`);

	// The uboot: link plugin runs on .md only (Sätteri); .mdx would ship broken links.
	if (file.endsWith('.mdx') && LINK.test(text)) errors.push(`${rel}: uboot: links only work in .md files`);
	LINK.lastIndex = 0;

	if (!haveUboot) continue;
	text.split('\n').forEach((line, i) => {
		for (const m of line.matchAll(LINK)) {
			linkTotal++;
			const [, path, from, to] = m;
			const n = linesOf(path);
			const where = `${rel}:${i + 1}`;
			if (n < 0) errors.push(`${where}: ${path} does not exist in ${VERSION}`);
			else if (from && (+from < 1 || +from > n || (to && (+to < +from || +to > n))))
				errors.push(`${where}: ${path}#L${from}${to ? '-' + to : ''} is out of range (file has ${n} lines)`);
		}
	});
}

// --- 3: translations -------------------------------------------------------
const key = (f) => relative(DOCS, f).replace(/^vi\//, '');
const en = new Map(files.filter((f) => !relative(DOCS, f).startsWith('vi/')).map((f) => [key(f), f]));
const vi = new Map(files.filter((f) => relative(DOCS, f).startsWith('vi/')).map((f) => [key(f), f]));

function changedAt(file) {
	if (git(['status', '--porcelain', '--', file])?.trim()) return statSync(file).mtimeMs / 1000;
	const t = git(['log', '-1', '--format=%ct', '--', file])?.trim();
	return t ? Number(t) : statSync(file).mtimeMs / 1000;
}

const untranslated = [];
for (const [k, f] of en) {
	const t = vi.get(k);
	if (!t) untranslated.push(k);
	else if (changedAt(f) > changedAt(t) + 60) warnings.push(`vi/${k}: older than the English page (update the translation)`);
}
for (const k of vi.keys()) if (!en.has(k)) errors.push(`vi/${k}: no English page with the same path`);
if (untranslated.length) warnings.push(`not translated yet (${untranslated.length}): ${untranslated.join(', ')}`);

// --- 4: style (Vale) ---------------------------------------------------------
// Rules in .vale/styles (see .vale.ini). Findings on lines changed since the last
// commit (or anywhere in a new page) are listed, and a Vale error there fails the
// check. Older findings get one summary line per page, so text written before a
// rule existed does not block an unrelated edit.
const vale = (() => {
	try {
		return execFileSync('vale', ['--output=JSON', '--no-exit', relative(ROOT, DOCS)], {
			cwd: ROOT,
			encoding: 'utf8',
			stdio: ['ignore', 'pipe', 'pipe'],
			maxBuffer: 64 * 1024 * 1024,
		});
	} catch (e) {
		return e.code === 'ENOENT' ? null : (e.stdout ?? null);
	}
})();
if (vale === null) {
	warnings.push('vale not found: style not checked (install it into ~/.local/bin)');
} else {
	const dirty = new Set(
		(git(['status', '--porcelain', '--untracked-files=all', '--', relative(ROOT, DOCS)]) ?? '')
			.split('\n')
			.filter(Boolean)
			.map((l) => l.slice(3).replace(/^.* -> /, '')),
	);
	// Lines of a file changed since HEAD, from `git diff -U0`. null means the whole
	// file is new.
	const changedLines = (file) => {
		const diff = git(['diff', '-U0', 'HEAD', '--', file]);
		if (diff === null || diff === '') return null;
		const lines = new Set();
		for (const m of diff.matchAll(/^@@ -\S+ \+(\d+)(?:,(\d+))? @@/gm)) {
			const start = +m[1];
			const count = m[2] === undefined ? 1 : +m[2];
			for (let i = 0; i < count; i++) lines.add(start + i);
		}
		return lines;
	};
	for (const [file, alerts] of Object.entries(JSON.parse(vale || '{}'))) {
		if (!alerts.length) continue;
		const changed = dirty.has(file) ? changedLines(file) : new Set();
		let older = 0;
		for (const a of alerts) {
			if (changed === null || changed.has(a.Line)) {
				const msg = `${file}:${a.Line}:${a.Span[0]}: ${a.Message} (${a.Check})`;
				(a.Severity === 'error' ? errors : warnings).push(`style: ${msg}`);
			} else older++;
		}
		if (older) warnings.push(`style: ${relative(DOCS, file)}: ${older} older finding(s), run \`vale ${file}\``);
	}
}

// --- report ----------------------------------------------------------------
console.log(`Checked ${files.length} pages, ${linkTotal} source links against ${VERSION}.`);
for (const w of warnings) console.log(`warning: ${w}`);
for (const e of errors) console.log(`error:   ${e}`);
if (errors.length) process.exit(1);
console.log(errors.length || warnings.length ? 'No errors.' : 'All good.');
