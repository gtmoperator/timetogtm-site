#!/usr/bin/env python3
"""Build the TimeToGTM site.

Each page body lives in src/<name>.html and starts with one metadata comment:
<!--meta {"path": "/guides/x/", "title": "...", "description": "...", "nav": "guides", "updated": "YYYY-MM-DD"} -->
Optional "faq": [[question, answer], ...] adds FAQPage structured data.

Run: python3 build.py   Output goes to docs/ (served by GitHub Pages).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "docs"
SITE = "https://timetogtm.com"
EMAIL = "lahiru@timetogtm.com"
LINKEDIN = "https://www.linkedin.com/in/lahiruadamsz"
NEWSLETTER = "https://timetogtm.substack.com"

ORG = {
    "@type": "ProfessionalService",
    "@id": SITE + "/#org",
    "name": "TimeToGTM",
    "legalName": "TimeToGTM, LLC",
    "url": SITE + "/",
    "logo": SITE + "/assets/logo-square.png",
    "email": EMAIL,
    "description": "Hands-on GTM strategy, systems and experiments to help businesses find and win customers.",
    "slogan": "Choose where to focus. Put your GTM into action.",
    "areaServed": "Worldwide (mostly US clients, remote)",
    "knowsAbout": ["Go-to-market strategy", "Outbound prospecting", "Sales process", "CRM setup", "Marketing experiments", "Content"],
    "founder": {"@id": SITE + "/#lahiru"},
    "sameAs": [NEWSLETTER],
}
PERSON = {
    "@type": "Person",
    "@id": SITE + "/#lahiru",
    "name": "Lahiru Adamsz",
    "jobTitle": "GTM Operator",
    "worksFor": {"@id": SITE + "/#org"},
    "email": EMAIL,
    "homeLocation": {"@type": "Place", "name": "Colombo, Sri Lanka"},
    "sameAs": [LINKEDIN, NEWSLETTER],
}

NAV = [
    ("what", "/what-a-gtm-operator-does/", "What I do", ""),
    ("guides", "/#guides", "Guides", "hide-sm"),
]

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="TimeToGTM">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="628">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-96.png" type="image/png" sizes="96x96">
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400;1,6..72,500&family=Red+Hat+Display:wght@500;600;700;800;900&display=swap">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{jsonld}</script>
{analytics}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="wordmark" href="/" aria-label="TimeToGTM home"><span class="small">TIME TO</span><span class="big">GTM</span></a>
    <nav class="nav" aria-label="Main">
{nav}
      <a class="cta-link" href="mailto:{email}">Email me</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <span>&copy; 2026 TimeToGTM, LLC &middot; Lahiru Adamsz, GTM Operator</span>
    <nav aria-label="Footer">
      <a href="mailto:{email}">{email}</a>
      <a href="{linkedin}" rel="me">LinkedIn</a>
      <a href="{newsletter}">Newsletter</a>
      <a href="/llms.txt">llms.txt</a>
    </nav>
  </div>
</footer>
</body>
</html>
"""

# Analytics: Google Analytics 4, account "TimeToGTM", property 504422523,
# web stream "My website" (measurement ID G-H7K0J5JZT2). Added 2026-12-01.
ANALYTICS = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-H7K0J5JZT2"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-H7K0J5JZT2');
</script>"""


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def build_page(src_file):
    text = src_file.read_text(encoding="utf-8")
    m = re.match(r"<!--meta (.*?) -->\n", text, re.S)
    if not m:
        raise SystemExit(f"No meta comment in {src_file}")
    meta = json.loads(m.group(1))
    body = text[m.end():]
    path = meta["path"]
    url = SITE + path

    graph = [ORG, PERSON]
    if path == "/":
        graph.append({"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "TimeToGTM", "publisher": {"@id": SITE + "/#org"}})
    else:
        graph.append({
            "@type": "Article",
            "headline": meta["h1"] if "h1" in meta else meta["title"],
            "description": meta["description"],
            "url": url,
            "datePublished": meta["published"],
            "dateModified": meta["updated"],
            "author": {"@id": SITE + "/#lahiru"},
            "publisher": {"@id": SITE + "/#org"},
            "mainEntityOfPage": url,
        })
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
        if path.startswith("/guides/"):
            crumbs.append({"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/#guides"})
        crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": meta.get("crumb", meta["title"]), "item": url})
        graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    if meta.get("faq"):
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in meta["faq"]],
        })
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)

    nav_lines = []
    for key, href, label, cls in NAV:
        attrs = f' class="{cls}"' if cls else ""
        current = ' aria-current="page"' if meta.get("nav") == key else ""
        nav_lines.append(f'      <a href="{href}"{attrs}{current}>{label}</a>')

    html = TEMPLATE.format(
        title=esc(meta["title"]), description=esc(meta["description"]), url=url, site=SITE,
        og_type="website" if path == "/" else "article", jsonld=jsonld, analytics=ANALYTICS,
        nav="\n".join(nav_lines), body=body, email=EMAIL, linkedin=LINKEDIN, newsletter=NEWSLETTER,
    )
    dest = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    if meta.get("file"):
        dest = OUT / meta["file"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    return meta, dest


def main():
    pages = [build_page(f) for f in sorted(SRC.glob("*.html"))]
    listed = [m for m, _ in pages if not m.get("file")]
    urls = "\n".join(
        f"  <url><loc>{SITE}{m['path']}</loc><lastmod>{m['updated']}</lastmod></url>" for m in listed
    )
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    for m, dest in pages:
        print(f"built {dest.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
