// The chapters of the book, in order, numbered from 1 like a book ("1. Getting started").
// Used by the sidebar (astro.config.mjs) and the Contents page (src/components/BookContents.astro).
//
// `dir` is the folder under src/content/docs (and src/content/docs/vi for Vietnamese).
// The appendix has no number. Chapters without `published: true` are being written: their
// pages are `draft: true`, so `astro build` leaves them out, and the sidebar and the Contents
// page show them only on the dev server.
const list = [
	{ dir: 'intro', en: 'Getting started', vi: 'Nhập môn', published: true },
	{ dir: 'build-system', en: 'Build system', vi: 'Hệ thống build', published: true },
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

const numbered = (n, dir, name) => (dir === 'appendix' ? name : `${n}. ${name}`);

export const chapters = list.map((c, i) => ({
	dir: c.dir,
	published: c.published ?? false,
	en: numbered(i + 1, c.dir, c.en),
	vi: numbered(i + 1, c.dir, c.vi),
}));
