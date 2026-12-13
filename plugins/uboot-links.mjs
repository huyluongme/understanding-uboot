// Turns `uboot:` links into links to the official U-Boot source at the pinned version.
//
//   [board_init_f](uboot:common/board_f.c#L1073)
//   -> https://git.u-boot-project.org/u-boot/u-boot/-/blob/v2026.10/common/board_f.c#L1073
//
// The version comes from the UBOOT_VERSION file, so bumping it updates every link.
// Works in .md files (Astro's Sätteri Markdown processor).
import { readFileSync } from 'node:fs';
import { defineMdastPlugin } from 'satteri';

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
