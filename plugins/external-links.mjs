// Opens links that leave the site (U-Boot source, TF-A docs, ...) in a new tab.
// Links inside the handbook (other posts, #fig-... anchors) still open in the same tab.
// Works in .md files (Astro's Sätteri Markdown processor), after uboot-links has turned
// `uboot:` links into https:// URLs.
import { defineHastPlugin } from 'satteri';

export const externalLinks = defineHastPlugin({
	name: 'external-links',
	element: {
		filter: ['a'],
		visit(node, ctx) {
			if (/^https?:\/\//.test(String(node.properties?.href ?? ''))) {
				ctx.setProperty(node, 'target', '_blank');
				ctx.setProperty(node, 'rel', 'noopener noreferrer');
			}
		},
	},
});
