// Turns `uboot:` links into links to the official U-Boot source at the pinned version.
//
//   [board_init_f](uboot:common/board_f.c#L1073)
//   -> https://git.u-boot-project.org/u-boot/u-boot/-/blob/v2026.10/common/board_f.c#L1073
//
// The version comes from the UBOOT_VERSION file, so bumping it updates every link.
// Works in .md files (Astro's Sätteri Markdown processor).
import { readFileSync } from 'node:fs';
import { defineHastPlugin, defineMdastPlugin } from 'satteri';

const version = readFileSync(new URL('../UBOOT_VERSION', import.meta.url), 'utf8').trim();
export const UBOOT_BLOB_BASE = `https://git.u-boot-project.org/u-boot/u-boot/-/blob/${version}/`;

const PREFIX = 'uboot:';
const resolve = (url) => UBOOT_BLOB_BASE + url.slice(PREFIX.length);

export const ubootLinks = defineMdastPlugin({
	name: 'uboot-links',
	link(node, ctx) {
		if (node.url?.startsWith(PREFIX)) ctx.setProperty(node, 'url', resolve(node.url));
	},
	definition(node, ctx) {
		if (node.url?.startsWith(PREFIX)) ctx.setProperty(node, 'url', resolve(node.url));
	},
});

// Printed pages lose the link targets, so each source link also carries a short form of its
// target, which custom.css prints after the link:
//   [leaves the CPU clock](uboot:board/sunxi/board.c#L667-L670) -> data-src="board/sunxi/board.c:667-670"
//   [`board.c`](uboot:board/sunxi/board.c#L582)                  -> data-src="board/sunxi/board.c:582"
// When the link text already is the whole path, only the lines are added, right after it:
//   [`doc/build/gcc.rst`](uboot:doc/build/gcc.rst#L26-L34)      -> data-src-lines=":26-34"
const LINES = /^L(\d+)(?:-L(\d+))?$/;
const textOf = (node) =>
	node.type === 'text' ? node.value : (node.children ?? []).map(textOf).join('');

export const ubootLinksPrint = defineHastPlugin({
	name: 'uboot-links-print',
	element: {
		filter: ['a'],
		visit(node, ctx) {
			const href = String(node.properties?.href ?? '');
			if (!href.startsWith(UBOOT_BLOB_BASE)) return;
			const [path, hash = ''] = decodeURI(href.slice(UBOOT_BLOB_BASE.length)).split('#');
			const m = LINES.exec(hash);
			const lines = m ? (m[2] ? `${m[1]}-${m[2]}` : m[1]) : '';
			if (textOf(node).trim() === path) {
				if (lines) ctx.setProperty(node, 'data-src-lines', `:${lines}`);
			} else {
				ctx.setProperty(node, 'data-src', lines ? `${path}:${lines}` : path);
			}
		},
	},
});
