import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';

export const collections = {
	docs: defineCollection({
		loader: docsLoader(),
		schema: docsSchema({
			extend: z.object({
				// Post number from the roadmap, e.g. "2.6".
				post: z.string().optional(),
				// U-Boot version the post was written and checked against.
				uboot_version: z.string().optional(),
			}),
		}),
	}),
};
