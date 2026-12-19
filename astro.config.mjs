// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { satteri } from '@astrojs/markdown-satteri';
import { pluginLineNumbers } from '@expressive-code/plugin-line-numbers';
import { ubootLinks, ubootLinksPrint } from './plugins/uboot-links.mjs';
import { headingNumbers } from './plugins/heading-numbers.mjs';
import { externalLinks } from './plugins/external-links.mjs';
import { chapters } from './src/chapters.mjs';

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
				{ label: 'Contents', translations: { vi: 'Mục lục' }, slug: 'contents' },
				{ label: 'Preface', translations: { vi: 'Lời nói đầu' }, slug: 'preface' },
				...chapters
					.filter((c) => c.published || devServer)
					.map((c) => ({
						label: c.en,
						translations: { vi: c.vi },
						collapsed: true,
						items: [{ autogenerate: { directory: c.dir } }],
					})),
			],
		}),
	],
});
