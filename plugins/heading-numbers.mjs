// Numbers the headings of a post like a book, from its `post` frontmatter:
//
//   post: "1.1"   ## Where it sits      ->  1.1.1. Where it sits
//                 ### Sub-section       ->  1.1.1.1. Sub-section
//
// The heading id stays the one Astro would give the unnumbered text, so links to
// `#where-it-sits` keep working. Pages without `post` (part indexes) are left alone.
// The page title and the sidebar are numbered in src/route-numbers.ts.
import Slugger from 'github-slugger';
import { defineMdastPlugin } from 'satteri';

export const headingNumbers = defineMdastPlugin({
	name: 'heading-numbers',
	before(_root, ctx) {
		const post = ctx.data.astro?.frontmatter?.post;
		ctx.data.headingNumbers = post ? { post: String(post), counts: [], slugger: new Slugger() } : null;
	},
	heading(node, ctx) {
		const state = ctx.data.headingNumbers;
		if (!state) return;

		// Every heading gets its id here, from the unnumbered text, so the slugger
		// sees all of them in order, as Astro's own would.
		const id = state.slugger.slug(ctx.textContent(node));
		const data = node.data ?? {};
		ctx.setProperty(node, 'data', { ...data, hProperties: { ...(data.hProperties ?? {}), id } });

		// Only number h2 and below in the page body, not inside lists, asides and such.
		if (node.depth < 2 || ctx.parent(node)?.type !== 'root') return;
		const level = node.depth - 2; // h2 -> 0, h3 -> 1, ...
		const { counts } = state;
		counts.length = level + 1;
		for (let i = 0; i < level; i++) counts[i] ??= 0;
		counts[level] = (counts[level] ?? 0) + 1;
		ctx.prependChild(node, { type: 'text', value: `${state.post}.${counts.join('.')}. ` });
	},
});
