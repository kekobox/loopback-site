# loopbackengineering.com

Static website for Loopback LLC. Every push to `main` is deployed by Cloudflare Workers Builds (`npx wrangler deploy`).

- `public/` – everything served on the site (pages, images, `_headers`, `robots.txt`, `sitemap.xml`)
- `wrangler.jsonc` – Worker name, asset directory and custom domains

## Network Briefing (blog)

Daily news posts live at `/blog/`. Each post is a JSON file in `blog/posts/YYYY-MM-DD.json`; `python3 tools/build_blog.py` turns them into `public/blog/` pages, the RSS feed (`/blog/feed.xml`) and `public/sitemap.xml`. Writing rules for the daily scheduled task are in `blog/AGENT.md`. Posts arrive as pull requests; merging one publishes it.
