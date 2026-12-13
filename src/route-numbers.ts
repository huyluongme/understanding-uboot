// Starlight route middleware: puts the post number in front of the page title,
// the browser tab title, the sidebar links and the previous/next links, e.g.
// "1.1. What U-Boot is and where it sits". The number is the `post` frontmatter.
// Headings inside a post are numbered by plugins/heading-numbers.mjs.
import { defineRouteMiddleware } from '@astrojs/starlight/route-data';
import { getCollection } from 'astro:content';

type Entry = { type: string; label: string; href?: string; entries?: Entry[] };

let posts: Map<string, string> | undefined;

// Page id without the locale, e.g. "intro/what-is-uboot", mapped to "1.1".
// Vietnamese pages that fall back to English use the English page's number.
async function postNumbers() {
	if (!posts) {
		posts = new Map();
		for (const e of await getCollection('docs')) {
			if (e.data.post) posts.set(e.id.replace(/^vi\//, ''), e.data.post);
		}
	}
	return posts;
}

// "/understanding-uboot/vi/intro/what-is-uboot/" -> "intro/what-is-uboot"
const base = import.meta.env.BASE_URL.replace(/\/$/, '');
const idFromHref = (href: string) =>
	href.slice(href.startsWith(base) ? base.length : 0).replace(/^\/(vi\/)?/, '').replace(/\/$/, '');

const numbered = (post: string | undefined, label: string) =>
	post && !label.startsWith(`${post}.`) ? `${post}. ${label}` : label;

export const onRequest = defineRouteMiddleware(async (context) => {
	const route = context.locals.starlightRoute;
	const numbers = await postNumbers();

	const post = route.entry.data.post;
	if (post) {
		const title = route.entry.data.title;
		route.entry.data.title = numbered(post, title);
		for (const tag of route.head) {
			if (tag.tag === 'title' && typeof tag.content === 'string' && tag.content.startsWith(title)) {
				tag.content = numbered(post, tag.content);
			}
		}
	}

	const label = (link: Entry) => {
		if (link.type === 'link' && link.href) link.label = numbered(numbers.get(idFromHref(link.href)), link.label);
		link.entries?.forEach(label);
	};
	(route.sidebar as Entry[]).forEach(label);
	const { prev, next } = route.pagination;
	if (prev) label(prev as Entry);
	if (next) label(next as Entry);
});
