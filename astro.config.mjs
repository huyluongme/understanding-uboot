// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { satteri } from '@astrojs/markdown-satteri';
import { pluginLineNumbers } from '@expressive-code/plugin-line-numbers';
import { ubootLinks, ubootLinksPrint } from './plugins/uboot-links.mjs';
import { headingNumbers } from './plugins/heading-numbers.mjs';
import { externalLinks } from './plugins/external-links.mjs';

// One sidebar group per chapter, numbered like a book ("1. Getting started").
// `dir` is the folder under src/content/docs (and src/content/docs/vi for Vietnamese).
// The appendix has no number. Chapters without `published: true` are being written: their
// pages are `draft: true`, so `astro build` leaves them out, and the sidebar shows them
// only on the dev server.
const parts = [
	{ dir: 'intro', en: 'Getting started', vi: 'Nhập môn', published: true },
	{ dir: 'build-system', en: 'Build system', vi: 'Hệ thống build' },
	{ dir: 'boot-flow', en: 'Boot flow', vi: 'Quy trình boot' },
	{ dir: 'driver-model', en: 'Device tree & Driver Model', vi: 'Device tree và Driver Model' },
	{ dir: 'code', en: 'How the code is organised', vi: 'Code được tổ chức thế nào' },
	{ dir: 'writing-code', en: 'Writing code', vi: 'Viết code' },
	{ dir: 'booting-os', en: 'Booting an OS', vi: 'Boot hệ điều hành' },
	{ dir: 'spl', en: 'SPL', vi: 'SPL' },
	{ dir: 'porting', en: 'Porting a board', vi: 'Port board' },
	{ dir: 'real-board', en: 'On real hardware', vi: 'Trên board thật' },
	{ dir: 'appendix', en: 'Appendix', vi: 'Phụ lục' },
];
const devServer = process.argv.includes('dev');

export default defineConfig({
	site: 'https://huyluongme.github.io',
	base: '/understanding-uboot',
	markdown: {
		processor: satteri({ mdastPlugins: [ubootLinks, headingNumbers], hastPlugins: [externalLinks, ubootLinksPrint] }),
	},
	vite: {
		// The local U-Boot clone lives in ./u-boot; keep the dev server away from it.
		server: { watch: { ignored: ['**/u-boot/**'] } },
	},
	integrations: [
		starlight({
			title: 'Understanding U-Boot',
			description: "A book on how U-Boot's code works and how to write and change it.",
			head: [{ tag: 'meta', attrs: { name: 'author', content: 'Huy D. Luong' } }],
			defaultLocale: 'root',
			locales: {
				root: { label: 'English', lang: 'en' },
				vi: { label: 'Tiếng Việt', lang: 'vi' },
			},
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/huyluongme/understanding-uboot' },
			],
			editLink: {
				baseUrl: 'https://github.com/huyluongme/understanding-uboot/edit/master/',
			},
			lastUpdated: true,
			customCss: ['./src/styles/custom.css'],
			// Off by default. A source excerpt whose lines the text names by number turns it on:
			// ```c showLineNumbers startLineNumber=184
			expressiveCode: {
				plugins: [pluginLineNumbers()],
				defaultProps: { showLineNumbers: false },
			},
			routeMiddleware: './src/route-numbers.ts',
			// Front matter first, unnumbered, then one group per chapter.
			sidebar: [
				{ label: 'Preface', translations: { vi: 'Lời nói đầu' }, slug: 'preface' },
				...parts
					.map((p, i) => ({ ...p, n: i + 1 }))
					.filter((p) => p.published || devServer)
					.map((p) => ({
						label: p.dir === 'appendix' ? p.en : `${p.n}. ${p.en}`,
						translations: { vi: p.dir === 'appendix' ? p.vi : `${p.n}. ${p.vi}` },
						collapsed: true,
						items: [{ autogenerate: { directory: p.dir } }],
					})),
			],
		}),
	],
});
