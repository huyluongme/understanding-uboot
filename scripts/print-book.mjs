// Builds a printable PDF of the book from the built site, laid out like a printed book.
//
//   npm run build && npm run book            # English
//   npm run book -- --lang vi                # Vietnamese
//
// The pages and their order come from the sidebar of the built site (dist/), so the PDF holds
// exactly what is published. Each page's content is read and cleaned up in Chrome, put together
// into one HTML file (build-print/book-<lang>.html), and laid out into pages by Paged.js with the
// rules in scripts/book.css: cover, copyright page, contents with page numbers, chapters starting
// on a right-hand page, running heads, page numbers, and footnotes for links into the U-Boot
// source. Chrome (google-chrome on the PATH, or $CHROME) prints the result to
// build-print/understanding-uboot-<lang>.pdf.
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import puppeteer from 'puppeteer-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const OUT = path.join(ROOT, 'build-print');
const BASE = '/understanding-uboot/';

const args = process.argv.slice(2);
const lang = args.includes('--lang') ? args[args.indexOf('--lang') + 1] : 'en';
const prefix = lang === 'en' ? '' : `${lang}/`;

const WORDS = {
	en: { contents: 'Contents' },
	vi: { contents: 'Mục lục' },
}[lang];

const CHROME = process.env.CHROME ?? '/usr/bin/google-chrome';

// --- Reading pages ------------------------------------------------------------------------

const htmlFile = (href) => path.join(DIST, href.slice(BASE.length), 'index.html');
// A page's key, used to keep its ids apart from other pages': "intro--what-is-uboot".
const keyOf = (href) => href.slice(BASE.length).replace(/\/$/, '').replace(/^vi\//, '').replace(/\//g, '--') || 'title';

// Runs in Chrome. Parses one built page and returns what the book needs from it.
function readPage(html, key, bookKeys, base) {
	const doc = new DOMParser().parseFromString(html, 'text/html');
	const out = { title: doc.querySelector('h1#_top')?.textContent.trim() ?? '' };

	// The sidebar: pages in reading order, with the chapter they belong to.
	out.sidebar = [...doc.querySelectorAll('nav.sidebar a[href]')]
		.filter((a) => a.getAttribute('href').startsWith(base))
		.map((a) => {
			const group = a.closest('details')?.querySelector('summary')?.textContent.trim() ?? '';
			return { href: a.getAttribute('href'), group };
		});

	// The title page: book title, author, edition and the copyright block.
	const hero = doc.querySelector('.hero');
	if (hero) {
		out.cover = {
			title: hero.querySelector('h1')?.textContent.trim(),
			author: hero.querySelector('.book-author')?.textContent.trim(),
			edition: hero.querySelector('.book-edition')?.textContent.trim(),
		};
	}

	const content = doc.querySelector('.sl-markdown-content');
	if (!content) return out;

	// Web-only parts: heading anchor icons, aside icons.
	content.querySelectorAll('.sl-anchor-link, .starlight-aside__icon').forEach((e) => e.remove());

	// Code blocks: Expressive Code's line divs become one plain <pre>, with the line numbers of a
	// numbered block and the +/- of a diff (CSS draws those on the site) as text.
	content.querySelectorAll('.expressive-code').forEach((ec) => {
		const diff = ec.querySelector('.ec-line.ins, .ec-line.del');
		const lines = [...ec.querySelectorAll('.ec-line')].map((l) => {
			const sign = l.classList.contains('ins') ? '+ ' : l.classList.contains('del') ? '- ' : '  ';
			const text = (diff ? sign : '') + (l.querySelector('.code') ?? l).textContent.replace(/\n$/, '');
			const number = l.querySelector('.gutter .ln')?.textContent.trim();
			return number ? `${number.padStart(4)}  ${text}` : text;
		});
		const pre = doc.createElement('pre');
		pre.className = lines.length <= 30 ? 'code keep' : 'code';
		const code = doc.createElement('code');
		code.textContent = lines.join('\n');
		pre.append(code);
		ec.replaceWith(pre);
	});

	// Ids: prefix every id with the page key, so pages cannot clash in one document.
	const ids = new Set();
	content.querySelectorAll('[id]').forEach((e) => {
		ids.add(e.id);
		e.id = `${key}--${e.id}`;
	});
	content.querySelectorAll('[marker-end], [marker-start]').forEach((e) => {
		for (const attr of ['marker-end', 'marker-start']) {
			const v = e.getAttribute(attr);
			if (v) e.setAttribute(attr, v.replace(/url\(#([^)]+)\)/, (_, id) => `url(#${key}--${id})`));
		}
	});

	// Links.
	content.querySelectorAll('a[href]').forEach((a) => {
		const href = a.getAttribute('href');
		const note = (text) => {
			const fn = doc.createElement('span');
			fn.className = 'footnote';
			fn.textContent = text;
			a.after(fn);
		};
		if (a.dataset.src) {
			note(a.dataset.src); // U-Boot source: file and lines in a footnote
		} else if (a.dataset.srcLines) {
			a.append(a.dataset.srcLines); // the text is the path already: add the lines
		} else if (href.startsWith('#')) {
			if (ids.has(href.slice(1))) a.setAttribute('href', `#${key}--${href.slice(1)}`);
		} else if (href.startsWith(base)) {
			// Another page of the book: point at it inside the PDF.
			const [p, hash] = href.split('#');
			const k = p.slice(base.length).replace(/\/$/, '').replace(/^vi\//, '').replace(/\//g, '--');
			if (bookKeys.includes(k)) a.setAttribute('href', hash ? `#${k}--${hash}` : `#${k}`);
		} else if (/^https?:/.test(href)) {
			note(href.replace(/^https?:\/\//, '').replace(/\/$/, ''));
		}
		a.removeAttribute('target');
		a.removeAttribute('rel');
	});

	// The title page's copyright block is kept separately, without the hero.
	const copyright = content.querySelector('.book-copyright');
	out.html = copyright ? copyright.innerHTML : content.innerHTML;
	return out;
}

// Runs in the book page after Paged.js. Numbers the pages (roman before the first chapter, then
// from 1), writes the running heads (the chapter on left pages, the section on right pages, none
// on the page where one starts) and fills in the page numbers of the contents.
function folios() {
	const roman = (n) =>
		[[10, 'x'], [9, 'ix'], [5, 'v'], [4, 'iv'], [1, 'i']].reduce((s, [v, r]) => {
			for (; n >= v; n -= v) s += r;
			return s;
		}, '');
	const pages = [...document.querySelectorAll('.pagedjs_page')];
	const first = pages.findIndex((p) => p.querySelector('.first-chapter:not([data-split-from])'));
	let chapter = '';
	let section = '';
	pages.forEach((p, i) => {
		const folio = first < 0 || i < first ? roman(i + 1) : String(i - first + 1);
		const titles = [...p.querySelectorAll('section > .page-title')];
		for (const t of titles) {
			const kind = t.parentElement.classList;
			if (kind.contains('front')) chapter = section = t.textContent;
			else if (kind.contains('chapter')) chapter = section = t.textContent;
			else section = t.textContent;
		}
		const head = titles.length ? '' : p.classList.contains('pagedjs_left_page') ? chapter : section;
		p.dataset.folio = folio;
		p.style.setProperty('--folio', JSON.stringify(folio));
		p.style.setProperty('--head', JSON.stringify(head));
	});
	document.querySelectorAll('.toc a[href^="#"]').forEach((a) => {
		const target = document.getElementById(a.getAttribute('href').slice(1));
		a.dataset.folio = target?.closest('.pagedjs_page')?.dataset.folio ?? '';
	});
}

// --- Putting the book together --------------------------------------------------------------

const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;');

async function main() {
	const titleFile = path.join(DIST, prefix, 'index.html');
	if (!existsSync(titleFile)) throw new Error(`${titleFile} not found: run npm run build first`);

	const browser = await puppeteer.launch({ executablePath: CHROME, args: ['--no-sandbox'] });
	try {
		const tab = await browser.newPage();
		const read = async (file, key, keys) =>
			tab.evaluate(readPage, await readFile(file, 'utf8'), key, keys, BASE);

		// The title page has no sidebar (splash template): the preface's sidebar gives the order.
		const title = await read(titleFile, 'title', []);
		const { sidebar } = await read(path.join(DIST, prefix, 'preface', 'index.html'), 'preface', []);
		// The site's Contents page is left out: the PDF has its own, with page numbers.
		const pages = sidebar.filter((p) => existsSync(htmlFile(p.href)) && keyOf(p.href) !== 'contents');
		const keys = pages.map((p) => keyOf(p.href));

		const parts = [];
		const toc = [];
		for (const [i, p] of pages.entries()) {
			const page = await read(htmlFile(p.href), keys[i], keys);
			// A chapter's index.md opens the chapter. Everything outside a chapter is front matter.
			const kind = !p.group ? 'front' : p.href.split('/').length === (lang === 'en' ? 4 : 5) ? 'chapter' : 'section';
			toc.push(`<li class="toc-${kind}"><a href="#${keys[i]}">${esc(page.title)}</a></li>`);
			const first = kind === 'chapter' && !parts.some((x) => x.startsWith('<section class="chapter'));
			parts.push(
				`<section class="${kind}${first ? ' first-chapter' : ''}" id="${keys[i]}"><h1 class="page-title">${esc(page.title)}</h1>${page.html}</section>`,
			);
		}

		const c = title.cover;
		const book = `<!doctype html>
<html lang="${lang}">
<head>
<meta charset="utf-8">
<title>${esc(c.title)}</title>
<meta name="author" content="${esc(c.author)}">
<style>${await readFile(path.join(ROOT, 'src/styles/custom.css'), 'utf8')}</style>
<style>${await readFile(path.join(ROOT, 'scripts/book.css'), 'utf8')}</style>
<script>${folios.toString()}
window.PagedConfig = { auto: true, after: () => { folios(); window.bookDone = true; } };</script>
<script src="${pathToFileURL(path.join(ROOT, 'node_modules/pagedjs/dist/paged.polyfill.js'))}"></script>
</head>
<body>
<section class="cover">
  <h1 class="book-title">${esc(c.title)}</h1>
  <p class="book-author">${esc(c.author)}</p>
  <p class="book-edition">${esc(c.edition)}</p>
</section>
<section class="copyright"><div class="book-copyright">${title.html}</div></section>
<nav class="toc"><h1 class="toc-title">${WORDS.contents}</h1><ul>${toc.join('')}</ul></nav>
${parts.join('\n')}
</body>
</html>`;

		await mkdir(OUT, { recursive: true });
		const bookFile = path.join(OUT, `book-${lang}.html`);
		await writeFile(bookFile, book);

		// Lay it out with Paged.js, then print.
		const pdfTab = await browser.newPage();
		pdfTab.on('console', (m) => m.type() === 'error' && console.error('chrome:', m.text()));
		await pdfTab.goto(pathToFileURL(bookFile).href, { waitUntil: 'load' });
		await pdfTab.waitForFunction('window.bookDone === true', { timeout: 300_000 });
		const pdfFile = path.join(OUT, `understanding-uboot-${lang}.pdf`);
		await pdfTab.pdf({ path: pdfFile, preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
		const n = await pdfTab.evaluate(() => document.querySelectorAll('.pagedjs_page').length);
		console.log(`${path.relative(ROOT, pdfFile)}: ${n} pages (${pages.length} pages of the site)`);
	} finally {
		await browser.close();
	}
}

main().catch((e) => {
	console.error(e.message);
	process.exit(1);
});
