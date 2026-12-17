import { defineConfig } from 'astro/config';

// On GitHub Pages the workflow passes SITE_URL and BASE_PATH (from actions/configure-pages).
export default defineConfig({
  site: process.env.SITE_URL || 'http://localhost:4321',
  base: process.env.BASE_PATH || '/',
  trailingSlash: 'always',
  build: { format: 'directory' },
});
