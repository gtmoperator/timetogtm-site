# timetogtm.com

The TimeToGTM website. Static HTML, hosted free on GitHub Pages from the `docs/` folder.

- Page bodies: `src/*.html` (each starts with a `<!--meta {...} -->` line: path, title, description, dates, optional FAQ).
- Shared header, footer and structured data: `build.py`.
- Styles and images: `docs/assets/`.
- Hand-written files in `docs/`: `robots.txt`, `llms.txt`, `CNAME`, `.nojekyll`.

Build: `python3 build.py` (writes `docs/*.html` and `docs/sitemap.xml`). Then commit and push; Pages redeploys in about a minute.
