#!/usr/bin/env python3
"""Build the Loopback Network Briefing (/blog) from blog/posts/*.json.

Usage:  python3 tools/build_blog.py          # build everything
        python3 tools/build_blog.py --check  # validate posts only

Reads the page shell (styles, header, footer) from public/privacy.html so the
blog always matches the rest of the site. Writes:
  public/blog/index.html, public/blog/<date>.html, public/blog/feed.xml,
  public/sitemap.xml, and the Briefing teaser on public/index.html
Standard library only.
"""
import html, json, re, sys
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "blog" / "posts"
PUB = ROOT / "public"
OUT = PUB / "blog"
SITE = "https://loopbackengineering.com"
BLOG_TITLE = "Network Briefing"
BLOG_DESC = ("Daily notes from Loopback on network, firewall, security and cloud "
             "news, with what each item means for the networks we run.")
CATEGORIES = ["Security advisory", "Threat activity", "Networking", "Data center",
              "Cloud", "AI & infrastructure", "Tools", "Outage", "Policy"]
TITLE_MAX = 60               # Google shows about 60 characters of a title
TITLE_RULE_FROM = "2026-12-17"  # earlier posts were published before the limit
STATIC_PAGES = [("/", None), ("/privacy", None), ("/terms", None), ("/cookies", None)]

e = lambda s: html.escape(str(s), quote=True)


def fail(msg):
    sys.exit(f"build_blog: {msg}")


def validate(p, path):
    for k in ("date", "title", "summary", "items"):
        if not p.get(k):
            fail(f"{path.name}: missing '{k}'")
    try:
        date.fromisoformat(p["date"])
    except ValueError:
        fail(f"{path.name}: bad date {p['date']!r}")
    if path.stem != p["date"]:
        fail(f"{path.name}: file name must equal date")
    if p["date"] >= TITLE_RULE_FROM and len(p["title"]) > TITLE_MAX:
        fail(f"{path.name}: title is {len(p['title'])} chars, keep it to {TITLE_MAX} or fewer")
    if not 3 <= len(p["items"]) <= 10:
        fail(f"{path.name}: needs 3-10 items")
    for i, it in enumerate(p["items"], 1):
        for k in ("headline", "category", "summary", "take", "source_name", "source_url"):
            if not str(it.get(k, "")).strip():
                fail(f"{path.name} item {i}: missing '{k}'")
        if it["category"] not in CATEGORIES:
            fail(f"{path.name} item {i}: category must be one of {CATEGORIES}")
        u = urlparse(it["source_url"])
        if u.scheme != "https" or not u.netloc:
            fail(f"{path.name} item {i}: source_url must be https")
        for k in ("summary", "take"):
            if len(it[k]) > 700:
                fail(f"{path.name} item {i}: '{k}' over 700 chars, keep it short")
            if "<" in it[k] or ">" in it[k]:
                fail(f"{path.name} item {i}: no HTML in '{k}'")


def load_posts():
    posts = []
    for f in sorted(POSTS.glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        validate(p, f)
        posts.append(p)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def shell():
    s = (PUB / "privacy.html").read_text(encoding="utf-8")
    css = s[s.index("<style>") + 7: s.index("</style>")]
    header = s[s.index('<header class="top">'): s.index("</header>") + 9]
    header = header.replace('<a href="/blog/">Briefing</a>', '<a href="/blog/" aria-current="page">Briefing</a>')
    tail = s[s.index("<footer>"):]
    return css, header, tail


BLOG_CSS = """
.paper.wide{max-width:52rem}
.kicker{font-family:var(--f-mono); font-size:.75rem; letter-spacing:.1em; text-transform:uppercase; color:var(--accent); margin-bottom:.5rem}
.lede{font-size:1.1rem; color:var(--ink-2); max-width:62ch}
.item{padding:1.4rem 0; border-top:1px solid var(--glass-line)}
.item:first-of-type{margin-top:1.5rem}
.item h2{margin:0 0 .5rem; font-size:1.2rem; line-height:1.3}
.tag{display:inline-block; font-family:var(--f-mono); font-size:.7rem; letter-spacing:.06em; text-transform:uppercase; padding:.15rem .55rem; border-radius:999px; border:1px solid var(--glass-line); color:var(--cyan); margin-bottom:.55rem}
.take{margin-top:.75rem; padding:.75rem 1rem; border-left:3px solid var(--accent); background:var(--glass); border-radius:0 12px 12px 0}
.take b{font-family:var(--f-mono); font-size:.72rem; letter-spacing:.08em; text-transform:uppercase; color:var(--accent); display:block; margin-bottom:.2rem}
.item h2 a.anchor{color:inherit; text-decoration:none}
.item h2 a.anchor:hover{color:var(--accent)}
.src{margin-top:.6rem; font-size:.88rem; color:var(--ink-2)}
.src a{color:var(--accent)}
.note{margin-top:2rem; font-size:.85rem; color:var(--ink-2)}
.list{list-style:none; padding:0!important; margin-top:1.5rem!important; gap:0!important}
.list li{border-top:1px solid var(--glass-line); padding:1.1rem 0; max-width:none}
.list li::marker{content:none}
.list a.t{font-family:var(--f-display); font-weight:700; font-size:1.15rem; color:var(--ink); text-decoration:none}
.list a.t:hover{color:var(--accent)}
.list p{color:var(--ink-2); margin-top:.3rem}
.pager{display:flex; justify-content:space-between; gap:1rem; margin-top:2rem; font-size:.92rem}
.pager a{color:var(--accent); text-decoration:none}
.cta{margin-top:2rem; padding:1rem 1.2rem; border:1px solid var(--glass-edge); border-radius:14px; background:var(--glass)}
"""

MENU_JS = """<script>
(function(){
  var top=document.querySelector('.top'), btn=top&&top.querySelector('.burger'), nav=document.getElementById('site-nav'); if(!btn||!nav) return;
  function set(open){ top.classList.toggle('open',open); btn.setAttribute('aria-expanded',open?'true':'false'); btn.setAttribute('aria-label',open?'Close menu':'Open menu'); }
  btn.addEventListener('click',function(){ set(!top.classList.contains('open')); });
  nav.addEventListener('click',function(ev){ if(ev.target.closest('a')) set(false); });
  document.addEventListener('keydown',function(ev){ if(ev.key==='Escape'&&top.classList.contains('open')){ set(false); btn.focus(); } });
})();
</script>"""


CVE_RE = re.compile(r"CVE-\d{4}-\d{4,}", re.I)


def anchors(items):
    """Stable, readable fragment ids: the CVE if the headline names one, else a slug of its first words."""
    seen, out = set(), []
    for it in items:
        m = CVE_RE.search(it["headline"])
        if m:
            a = m.group(0).lower()
        else:
            words = re.findall(r"[a-z0-9]+", it["headline"].lower())
            a = "-".join(words[:6]) or "item"
        base, k = a, 2
        while a in seen:
            a, k = f"{base}-{k}", k + 1
        seen.add(a)
        out.append(a)
    return out


def nice_date(d):
    d = date.fromisoformat(d)
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


def page(title, desc, path, body, css, header, tail, extra_head=""):
    url = SITE + path
    footer = tail[: tail.index("</footer>") + 9]
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Loopback {BLOG_TITLE}" href="/blog/feed.xml">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Loopback LLC">
<meta property="og:url" content="{e(url)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
{extra_head}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Raleway:wght@600;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Raleway:wght@600;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap"></noscript>
<style>{css}{BLOG_CSS}</style>
</head>
<body>
<div class="aurora" aria-hidden="true"><i></i><i></i><i></i></div>
{header}
<main class="doc">
  <div class="wrap">
    <article class="paper wide">
{body}
    </article>
  </div>
</main>
{footer}
{MENU_JS}
</body>
</html>
"""


NOTE = ("Summaries are written by Loopback in our own words; follow the source links for the "
        "full reporting and vendor guidance. Nothing here is a substitute for checking your "
        "own vendor advisories before you change a production network.")


def post_body(p, prev_p, next_p):
    items = []
    for n, (it, a) in enumerate(zip(p["items"], anchors(p["items"])), 1):
        items.append(f"""<section class="item" id="{e(a)}"><span id="item-{n}"></span>
  <span class="tag">{e(it['category'])}</span>
  <h2><a class="anchor" href="#{e(a)}">{e(it['headline'])}</a></h2>
  <p>{e(it['summary'])}</p>
  <div class="take"><b>What it means for your network</b><p>{e(it['take'])}</p></div>
  <p class="src">Source: <a href="{e(it['source_url'])}" rel="noopener" target="_blank">{e(it['source_name'])}</a></p>
</section>""")
    pager = '<nav class="pager" aria-label="More briefings">'
    pager += f'<a href="/blog/{next_p["date"]}">← {e(nice_date(next_p["date"]))}</a>' if next_p else "<span></span>"
    pager += f'<a href="/blog/{prev_p["date"]}">{e(nice_date(prev_p["date"]))} →</a>' if prev_p else "<span></span>"
    pager += "</nav>"
    return f"""      <a class="back" href="/blog/">← All briefings</a>
      <p class="kicker">{BLOG_TITLE}</p>
      <h1>{e(p['title'])}</h1>
      <p class="meta"><time datetime="{p['date']}">{e(nice_date(p['date']))}</time> · Loopback engineering team</p>
      <p class="lede">{e(p['summary'])}</p>
{chr(10).join(items)}
      <p class="note">{e(NOTE)}</p>
      <div class="cta"><p>Planning a firewall migration or a change window that one of these items affects? <a href="/#contact">Request a call</a> and we will talk it through.</p></div>
      {pager}"""


def index_body(posts):
    lis = "\n".join(
        f'<li><p class="label"><time datetime="{p["date"]}">{e(nice_date(p["date"]))}</time></p>'
        f'<a class="t" href="/blog/{p["date"]}">{e(p["title"])}</a><p>{e(p["summary"])}</p></li>'
        for p in posts)
    return f"""      <a class="back" href="/">← Back to home</a>
      <p class="kicker">Loopback</p>
      <h1>{BLOG_TITLE}</h1>
      <p class="lede">{e(BLOG_DESC)}</p>
      <p class="src"><a href="/blog/feed.xml">RSS feed</a></p>
      <ul class="list">
{lis}
      </ul>"""


def rss(posts):
    def rfc(d):
        return format_datetime(datetime.fromisoformat(d + "T07:00:00").replace(tzinfo=timezone.utc))
    items = "".join(
        f"""
  <item>
    <title>{e(p['title'])}</title>
    <link>{SITE}/blog/{p['date']}</link>
    <guid isPermaLink="true">{SITE}/blog/{p['date']}</guid>
    <pubDate>{rfc(p['date'])}</pubDate>
    <description>{e(p['summary'])}</description>
  </item>""" for p in posts[:30])
    last = rfc(posts[0]["date"]) if posts else ""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Loopback {BLOG_TITLE}</title>
  <link>{SITE}/blog/</link>
  <atom:link href="{SITE}/blog/feed.xml" rel="self" type="application/rss+xml"/>
  <description>{e(BLOG_DESC)}</description>
  <language>en-us</language>
  <lastBuildDate>{last}</lastBuildDate>{items}
</channel>
</rss>
"""


def sitemap(posts):
    old = (PUB / "sitemap.xml").read_text(encoding="utf-8")
    lastmods = dict(re.findall(r"<loc>https://loopbackengineering\.com(/[^<]*)</loc><lastmod>([^<]+)</lastmod>", old))
    rows = [(p, lastmods.get(p, "2026-11-09")) for p, _ in STATIC_PAGES]
    if posts:  # the homepage carries the latest Briefing cards, so it changes with every post
        rows[0] = ("/", max(rows[0][1], posts[0]["date"]))
    if posts:
        rows.append(("/blog/", posts[0]["date"]))
        rows += [(f"/blog/{p['date']}", p["date"]) for p in posts]
    body = "\n".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in rows)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'


def teaser(posts):
    if not posts:
        return '        <p class="intro">Our daily notes on network, firewall and security news start soon.</p>'
    p = posts[0]
    cards = "\n".join(
        f'          <li><a href="/blog/{p["date"]}#{e(a)}"><span class="tag">{e(it["category"])}</span>'
        f'<strong>{e(it["headline"])}</strong></a></li>'
        for it, a in list(zip(p["items"], anchors(p["items"])))[:3])
    return f"""        <p class="intro">Each morning we pick the advisories, incidents and releases that matter to enterprise network and firewall teams, and add a short note on what to do about them.</p>
        <ul class="bcards">
{cards}
        </ul>
        <div class="bmeta">
          <p class="label">Latest edition · <time datetime="{p['date']}">{e(nice_date(p['date']))}</time></p>
          <div class="cta"><a class="btn" href="/blog/{p['date']}">Read the latest briefing</a><a class="btn" href="/blog/">All briefings</a></div>
        </div>"""


def update_home(posts):
    f = PUB / "index.html"
    s = f.read_text(encoding="utf-8")
    a, b = "<!-- BRIEFING:START -->", "<!-- BRIEFING:END -->"
    if a not in s or b not in s:
        fail("index.html is missing the BRIEFING markers")
    s = s[: s.index(a) + len(a)] + "\n" + teaser(posts) + "\n" + s[s.index(b):]
    a, b = "<!-- HERO-BRIEFING:START -->", "<!-- HERO-BRIEFING:END -->"
    if a in s and b in s:
        hero = ""
        if posts:
            p = posts[0]
            d = date.fromisoformat(p["date"])
            hero = (f'      <a class="ticker" href="/blog/{p["date"]}"><b>Briefing · {d.strftime("%b")} {d.day}</b>'
                    f'<span>{e(p["items"][0]["headline"])}</span><i aria-hidden="true">→</i></a>')
        s = s[: s.index(a) + len(a)] + "\n" + hero + ("\n" if hero else "") + s[s.index(b):]
    f.write_text(s, encoding="utf-8")


def main():
    posts = load_posts()
    if "--check" in sys.argv:
        print(f"build_blog: {len(posts)} post(s) valid")
        return
    css, header, tail = shell()
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("20*.html"):
        f.unlink()
    for i, p in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
                         "datePublished": p["date"], "author": {"@type": "Organization", "name": "Loopback LLC"},
                         "publisher": {"@type": "Organization", "name": "Loopback LLC"},
                         "mainEntityOfPage": f"{SITE}/blog/{p['date']}"}).replace("</", "<\\/")
        extra = f'<script type="application/ld+json">{ld}</script>\n'
        (OUT / f"{p['date']}.html").write_text(
            page(f"{p['title']} | Loopback", p["summary"], f"/blog/{p['date']}",
                 post_body(p, newer, older), css, header, tail, extra), encoding="utf-8")
    (OUT / "index.html").write_text(
        page(f"{BLOG_TITLE} | Loopback LLC", BLOG_DESC, "/blog/", index_body(posts), css, header, tail),
        encoding="utf-8")
    (OUT / "feed.xml").write_text(rss(posts), encoding="utf-8")
    (PUB / "sitemap.xml").write_text(sitemap(posts), encoding="utf-8")
    update_home(posts)
    print(f"build_blog: built {len(posts)} post(s)")


if __name__ == "__main__":
    main()
