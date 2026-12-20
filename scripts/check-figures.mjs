// Measures the text of every figure in Chrome and lists what does not fit: text that leaves its
// box or the figure, and text that overlaps other text. Needs the dev server (npm run dev).
//
//   node scripts/check-figures.mjs                 # every page with figures, EN and VI
//   node scripts/check-figures.mjs intro/first-boot
import { readdirSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const DOCS = join(ROOT, 'src/content/docs');
const BASE = 'http://localhost:4321/understanding-uboot/';
const only = process.argv[2];

const walk = (d) => readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(d, e.name)) : [join(d, e.name)]));
const pages = walk(DOCS)
	.filter((f) => f.endsWith('.md') && readFileSync(f, 'utf8').includes('data-fig='))
	.map((f) => relative(DOCS, f).replace(/(\/index)?\.md$/, ''))
	.filter((p) => !only || p.endsWith(only));

// Runs in the page.
function measure() {
	const out = [];
	for (const fig of document.querySelectorAll('figure.figure[data-fig]')) {
		const svg = fig.querySelector('svg');
		const vb = svg.viewBox.baseVal;
		const box = (e) => { const b = e.getBBox(); return { l: b.x, t: b.y, r: b.x + b.width, b: b.y + b.height }; };
		const rects = [...svg.querySelectorAll('rect, polygon')].map(box);
		const texts = [...svg.querySelectorAll('text:not(.term)')].map((e) => ({ ...box(e), s: e.textContent, c: e.getAttribute('class') }));
		const say = (what, t, by) => out.push(`${fig.dataset.fig}: ${what} by ${by.toFixed(0)}: "${t.s}" [${t.c}]`);
		texts.forEach((t, i) => {
			const over = Math.max(vb.x - t.l, t.r - (vb.x + vb.width));
			if (over > 0.5) say('leaves the figure', t, over);
			// The box it was written into: the smallest one around the middle of the text.
			const cx = (t.l + t.r) / 2, cy = (t.t + t.b) / 2;
			const home = rects
				.filter((r) => r.l <= cx && cx <= r.r && r.t <= cy && cy <= r.b)
				.sort((a, b) => (a.r - a.l) * (a.b - a.t) - (b.r - b.l) * (b.b - b.t))[0];
			if (home) {
				const o = Math.max(home.l - t.l, t.r - home.r) + 2;
				if (o > 0.5) say('leaves its box', t, o);
			}
			for (const u of texts.slice(i + 1)) {
				const w = Math.min(t.r, u.r) - Math.max(t.l, u.l), h = Math.min(t.b, u.b) - Math.max(t.t, u.t);
				if (w > 1 && h > 5) say(`overlaps "${u.s}"`, t, w);
			}
		});
	}
	return { figures: document.querySelectorAll('figure.figure[data-fig]').length, out };
}

const browser = await puppeteer.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--no-sandbox'] });
let figures = 0;
let found = 0;
const queue = [...pages];
await Promise.all(
	Array.from({ length: 4 }, async () => {
		const tab = await browser.newPage();
		await tab.setViewport({ width: 1400, height: 1000 });
		for (let p; (p = queue.shift()); ) {
			await tab.goto(`${BASE}${p}/`, { waitUntil: 'load' });
			const r = await tab.evaluate(measure);
			figures += r.figures;
			found += r.out.length;
			for (const l of r.out) console.log(`${p}: ${l}`);
		}
	}),
);
await browser.close();
console.log(`${figures} figures on ${pages.length} pages, ${found} problem(s).`);
process.exit(found ? 1 : 0);
