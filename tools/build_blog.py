#!/usr/bin/env python3
"""Build the blog from Markdown files in posts/.

Each post is a file named YYYY-MM-DD-short-title.md that starts with a few
settings between --- lines, then the text in Markdown:

    ---
    title: What happens when you ask a chatbot to defend an error
    summary: One or two sentences shown in the list and in link previews.
    tags: health, AI
    lang: en            (use ml for Malayalam)
    draft: false        (true keeps it off the site)
    ---
    Your text here...

Output (written into public/blog/, which is not stored in git):
    public/blog/index.html            list of posts
    public/blog/<slug>/index.html     one page per post
    public/blog/feed.xml              RSS feed
    public/blog/posts.json            latest posts, read by the home page
"""
import html
import json
import math
import re
import shutil
import sys
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

import markdown

SITE = "https://akpk.me"
AUTHOR = "Arun Kumar P K"
ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
OUT = ROOT / "public" / "blog"

FONTS = ("https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600"
         "&family=Public+Sans:wght@400;500;600&family=Noto+Serif+Malayalam:wght@400;600&display=swap")

e = html.escape


def parse(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    meta, body = {}, text
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                v = v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                    v = v[1:-1]
                meta[k.strip().lower()] = v
        body = m.group(2)
    fm = re.match(r"^(\d{4}-\d{2}-\d{2})-(.+)\.md$", path.name)
    if not fm:
        print(f"skip {path.name}: name must look like 2026-12-05-short-title.md", file=sys.stderr)
        return None
    if meta.get("draft", "").lower() in ("true", "yes", "1"):
        return None
    d = date.fromisoformat(meta.get("date", fm.group(1)))
    slug = re.sub(r"[^a-z0-9-]+", "-", fm.group(2).lower()).strip("-")
    md = markdown.Markdown(extensions=["extra", "sane_lists", "smarty"])
    body_html = md.convert(body)
    words = len(re.sub(r"[#>*_`\-]+", " ", body).split())  # split on spaces: works for Malayalam too
    title = meta.get("title") or slug.replace("-", " ").capitalize()
    summary = meta.get("summary") or re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", body_html))[:180].rsplit(" ", 1)[0] + "…"
    return {
        "slug": slug, "date": d, "title": title, "summary": summary,
        "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        "lang": meta.get("lang", "en"), "html": body_html,
        "minutes": max(1, math.ceil(words / 200)),
        "url": f"/blog/{slug}/",
    }


def fmt(d):
    return f"{d.day} {d.strftime('%B %Y')}"


CSS = """
:root{--bg:#fff;--ink:#15171c;--sub:#3d424d;--mute:#5b616e;--line:#dde1e7;--line2:#c9ced8;--link:#0b4f8a;--red:#b3141f;--tint:#f4f6f8;--card:#fff;--hi:rgba(11,79,138,.10);color-scheme:light}
:root[data-theme=dark]{--bg:#0f1217;--ink:#e8eaee;--sub:#bcc1cb;--mute:#9aa1ad;--line:#272c35;--line2:#363c47;--link:#8cbcf0;--red:#ff7a82;--tint:#151920;--card:#1b2028;--hi:rgba(140,188,240,.13);color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 'Public Sans',system-ui,sans-serif;overflow-x:clip}
a{color:var(--link)}a:hover{color:var(--red)}
:focus-visible{outline:3px solid var(--link);outline-offset:3px}
h1,h2,h3{font-family:'Literata',Georgia,serif;font-weight:600}
html{scroll-behavior:smooth;scroll-padding-top:76px}
@view-transition{navigation:auto}header{view-transition-name:site-header}::view-transition-old(root),::view-transition-new(root){animation-duration:.25s}@media (prefers-reduced-motion:reduce){@view-transition{navigation:none}}
header{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
nav{max-width:1240px;margin:0 auto;padding:10px max(5vw,16px);display:flex;gap:8px 24px;align-items:center;justify-content:space-between}
.brand{font-family:'Literata',Georgia,serif;font-weight:600;font-size:22px;color:var(--ink);text-decoration:none;white-space:nowrap;margin-right:auto}
.links{display:flex;gap:0 22px;font-size:15px;font-weight:500;align-items:center}
.links a{padding:10px 0;text-decoration:none;white-space:nowrap}
.links a[aria-current]{color:var(--ink)}
.links a.navcta{display:inline-flex;align-items:center;min-height:40px;padding:0 16px;margin-left:4px;border-radius:999px;background:#0b4f8a;color:#fff;font-weight:600}
.links a.navcta:hover{filter:brightness(1.12);color:#fff}
[data-theme=dark] .links a.navcta{background:#3d82c7}
.tools{display:flex;gap:6px}
.icon.menuBtn{display:none}
@media(max-width:1100px){.icon.menuBtn{display:inline-flex}nav{gap:8px}.brand{font-size:21px}
.links{display:none;position:absolute;left:0;right:0;top:100%;flex-direction:column;align-items:stretch;background:var(--bg);border-bottom:1px solid var(--line);padding:6px max(5vw,16px) 12px;box-shadow:0 12px 24px rgba(0,0,0,.08)}
header.open .links{display:flex}
.links a{padding:12px 0;font-size:17px;border-bottom:1px solid var(--line)}
.links a.navcta{justify-content:center;margin:10px 0 0;min-height:48px;border-bottom:0}}
.icon{width:44px;height:44px;border-radius:8px;border:1px solid var(--line2);background:var(--card);display:inline-flex;align-items:center;justify-content:center;cursor:pointer;color:inherit}
.icon svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.moon{display:none}[data-theme=dark] .moon{display:block}[data-theme=dark] .sun{display:none}
@media(max-width:640px){.brand{font-size:19px}.bio{flex-direction:column;align-items:flex-start}.prose{font-size:18px}}
main{max-width:1240px;margin:0 auto;padding:clamp(40px,6vw,80px) max(5vw,16px)}
.col{max-width:720px;margin:0 auto}
.kicker{margin:0 0 10px;font-size:15px;color:var(--mute)}
.kicker a{color:var(--mute)}
h1{font-size:clamp(32px,4.6vw,48px);line-height:1.12;margin:0 0 14px;text-wrap:balance}
.dek{font-size:20px;line-height:1.5;color:var(--sub);margin:0 0 22px}
.meta{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:15px;color:var(--mute);padding-bottom:22px;border-bottom:1px solid var(--line);margin-bottom:32px}
.tag{display:inline-block;font-size:13px;font-weight:600;padding:2px 10px;border-radius:999px;background:var(--hi);color:var(--link)}
.prose{font:19px/1.75 'Literata',Georgia,serif;overflow-wrap:break-word}
.col,h1,.dek,.pl,.ps{overflow-wrap:break-word}
.prose[lang=ml],h1[lang=ml],.dek[lang=ml],.pl[lang=ml]{font-family:'Noto Serif Malayalam','Literata',serif}
.prose p,.prose ul,.prose ol,.prose blockquote,.prose pre,.prose table{margin:0 0 1.2em}
.prose h2{font-size:28px;line-height:1.25;margin:1.6em 0 .5em}
.prose h3{font-size:22px;margin:1.4em 0 .4em}
.prose img{max-width:100%;height:auto;border-radius:6px}
.prose blockquote{margin-left:0;padding-left:20px;border-left:3px solid var(--link);color:var(--sub)}
.prose code{font-size:.85em;background:var(--tint);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
.prose pre{background:var(--tint);padding:16px;border-radius:6px;overflow-x:auto}.prose pre code{background:none;padding:0}
.prose table{border-collapse:collapse;width:100%;font:15px/1.5 'Public Sans',sans-serif;display:block;overflow-x:auto}
.prose th,.prose td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left}
.prose hr{border:0;border-top:1px solid var(--line);margin:2em 0}
.prose .footnote{font-size:15px;color:var(--sub)}
.share{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:40px 0 0;padding-top:24px;border-top:1px solid var(--line)}
.share span{font-size:15px;color:var(--mute);margin-right:4px}
.sbtn{display:inline-flex;align-items:center;min-height:40px;padding:0 14px;border-radius:6px;border:1px solid var(--line2);background:var(--card);color:var(--ink);font:500 14px 'Public Sans',sans-serif;text-decoration:none;cursor:pointer}
.sbtn:hover{border-color:var(--link);color:var(--link)}
.bio{display:flex;gap:16px;align-items:center;margin:36px 0 0;padding:20px;background:var(--tint);border-radius:8px}
.bio img{width:64px;height:64px;border-radius:50%;object-fit:cover;flex:none}
.bio p{margin:0;font-size:15px;color:var(--sub)}.bio b{color:var(--ink)}
.more{margin-top:36px;display:flex;flex-wrap:wrap;gap:12px 24px;justify-content:space-between;font-weight:600}
.plist{list-style:none;margin:0;padding:0;border-top:2px solid var(--ink)}
.plist li{padding:24px 0;border-bottom:1px solid var(--line)}
.pd{font-size:14px;color:var(--mute);margin-bottom:4px}
.pl{display:block;font:600 24px/1.3 'Literata',Georgia,serif;color:var(--ink);text-decoration:none;margin-bottom:6px}
.pl:hover{color:var(--link)}
.ps{margin:0;color:var(--sub)}
.empty{padding:40px 0;color:var(--sub)}
footer{border-top:1px solid var(--line);margin-top:40px}
footer div{max-width:1240px;margin:0 auto;padding:24px max(5vw,16px);display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:space-between;font-size:14px;color:var(--mute)}
"""

THEME_INIT = ("<script>(function(){var t;try{t=localStorage.getItem('theme')}catch(e){}"
              "if(t!=='light'&&t!=='dark'){t=window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}"
              "document.documentElement.setAttribute('data-theme',t)})();</script>")

THEME_BTN = ('<button class="icon" id="themeBtn" type="button" aria-label="Switch light or dark mode">'
             '<svg class="sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
             '<svg class="moon" viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg></button>')

MENU_BTN = ('<button class="icon menuBtn" id="menuBtn" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="links">'
            '<svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>')

FOOT_JS = """<script>{
const h=document.querySelector('header'),mb=document.getElementById('menuBtn');
mb.addEventListener('click',()=>{const o=h.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
document.addEventListener('click',e=>{if(h.classList.contains('open')&&(!h.contains(e.target)||e.target.closest('.links a'))){h.classList.remove('open');mb.setAttribute('aria-expanded','false')}});
const r=document.documentElement;
document.getElementById('themeBtn').addEventListener('click',()=>{const n=r.getAttribute('data-theme')==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{localStorage.setItem('theme',n)}catch(e){}});
const c=document.getElementById('copyLink');
if(c)c.addEventListener('click',()=>{const done=()=>{c.textContent='Link copied';setTimeout(()=>{c.textContent='Copy link'},1600)};try{navigator.clipboard.writeText(location.href).then(done,()=>{c.textContent='Copy from the address bar'})}catch(e){c.textContent='Copy from the address bar'}});
}</script>"""


def page(title, desc, url, body, og_type="website", current="blog", extra_head="", robots=""):
    full = SITE + url
    links = ('<a href="/#research">Digital health</a><a href="/#work">Work</a>'
             f'<a href="/blog/"{" aria-current=page" if current == "blog" else ""}>Blog</a>'
             '<a href="/#career">Career</a><a href="/#about">About</a><a href="/#contact">Contact</a>'
             '<a href="/#book" class="navcta">Book a meeting</a>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{e(full)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{e(full)}">
<meta property="og:image" content="{SITE}/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@akpk_in">
<link rel="alternate" type="application/rss+xml" title="{AUTHOR}: Blog" href="/blog/feed.xml">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1217" media="(prefers-color-scheme: dark)">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='24' cy='26' r='16' fill='%231f8a5b' fill-opacity='.85'/%3E%3Ccircle cx='40' cy='26' r='16' fill='%230b4f8a' fill-opacity='.85'/%3E%3Ccircle cx='32' cy='40' r='16' fill='%23b3141f' fill-opacity='.85'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS}" rel="stylesheet">
{THEME_INIT}
{extra_head}
<style>{CSS}</style>
</head>
<body>
<header><nav aria-label="Main"><a class="brand" href="/">{AUTHOR}</a><div class="links" id="links">{links}</div><div class="tools">{MENU_BTN}{THEME_BTN}</div></nav></header>
<main>{body}</main>
<footer><div><span>© {date.today().year} {AUTHOR}</span><span><a href="/blog/feed.xml">RSS feed</a> · <a href="/#contact">Contact</a></span></div></footer>
{FOOT_JS}
</body>
</html>
"""


def post_page(p, newer, older):
    full = SITE + p["url"]
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in p["tags"])
    share = (f'<div class="share"><span>Share</span>'
             f'<a class="sbtn" href="https://x.com/intent/post?url={e(full)}&amp;text={e(p["title"])}" target="_blank" rel="noopener">X</a>'
             f'<a class="sbtn" href="https://wa.me/?text={e(p["title"] + " " + full)}" target="_blank" rel="noopener">WhatsApp</a>'
             f'<button class="sbtn" type="button" id="copyLink">Copy link</button></div>')
    nav = '<div class="more">'
    nav += f'<a href="{older["url"]}">← {e(older["title"])}</a>' if older else '<span></span>'
    nav += f'<a href="{newer["url"]}">{e(newer["title"])} →</a>' if newer else '<a href="/blog/">All posts →</a>'
    nav += '</div>'
    ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
                     "description": p["summary"], "datePublished": p["date"].isoformat(), "inLanguage": p["lang"],
                     "author": {"@type": "Person", "name": AUTHOR, "url": SITE + "/"}, "image": SITE + "/og.jpg",
                     "mainEntityOfPage": full}, ensure_ascii=False)
    body = f"""<article class="col">
<p class="kicker"><a href="/blog/">Blog</a></p>
<h1 lang="{e(p['lang'])}">{e(p['title'])}</h1>
<p class="dek" lang="{e(p['lang'])}">{e(p['summary'])}</p>
<div class="meta"><time datetime="{p['date'].isoformat()}">{fmt(p['date'])}</time><span>{p['minutes']} min read</span>{tags}</div>
<div class="prose" lang="{e(p['lang'])}">
{p['html']}
</div>
{share}
<div class="bio"><img src="/photo.jpg" alt="" width="64" height="64"><p><b>{AUTHOR}</b> is a computational sociologist and critical technology scholar working on digital health and AI governance. <a href="/">More about him</a> · <a href="/#book">Book a meeting</a></p></div>
{nav}
</article>"""
    head = f'<meta property="article:published_time" content="{p["date"].isoformat()}"><script type="application/ld+json">{ld}</script>'
    return page(f"{p['title']} | {AUTHOR}", p["summary"], p["url"], body, "article", extra_head=head)


def index_page(posts):
    if posts:
        items = "".join(
            f'<li><div class="pd"><time datetime="{p["date"].isoformat()}">{fmt(p["date"])}</time> · {p["minutes"]} min read</div>'
            f'<a class="pl" href="{p["url"]}" lang="{e(p["lang"])}">{e(p["title"])}</a>'
            f'<p class="ps" lang="{e(p["lang"])}">{e(p["summary"])}</p></li>' for p in posts)
        lst = f'<ul class="plist">{items}</ul>'
    else:
        lst = '<p class="empty">The first post is on its way.</p>'
    body = f"""<div class="col">
<h1>Blog</h1>
<p class="dek">Notes on technology, health and society in the Global South, in English and Malayalam.</p>
{lst}
</div>"""
    return page(f"Blog | {AUTHOR}", "Notes by Arun Kumar P K on technology, health and society in the Global South.", "/blog/", body)


def feed(posts):
    items = "".join(
        f"<item><title>{e(p['title'])}</title><link>{SITE}{p['url']}</link><guid>{SITE}{p['url']}</guid>"
        f"<pubDate>{format_datetime(datetime(p['date'].year, p['date'].month, p['date'].day, tzinfo=timezone.utc))}</pubDate>"
        f"<description>{e(p['summary'])}</description></item>" for p in posts[:20])
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{AUTHOR}: Blog</title>'
            f"<link>{SITE}/blog/</link><description>Notes on technology, health and society in the Global South.</description>"
            f"<language>en</language>{items}</channel></rss>\n")


def main():
    posts = [p for p in (parse(f) for f in sorted(POSTS.glob("*.md")) if f.name.lower() != "readme.md") if p]
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "index.html").write_text(index_page(posts), encoding="utf-8")
    for i, p in enumerate(posts):
        d = OUT / p["slug"]
        d.mkdir()
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        (d / "index.html").write_text(post_page(p, newer, older), encoding="utf-8")
    (OUT / "feed.xml").write_text(feed(posts), encoding="utf-8")
    (OUT / "posts.json").write_text(json.dumps(
        [{"title": p["title"], "summary": p["summary"], "url": p["url"], "date": p["date"].isoformat(),
          "nice": fmt(p["date"]), "minutes": p["minutes"], "lang": p["lang"]} for p in posts[:6]],
        ensure_ascii=False), encoding="utf-8")
    # sitemap (home, blog, posts) and a site-wide "page not found"
    today = date.today().isoformat()
    urls = [(SITE + "/", today), (SITE + "/blog/", posts[0]["date"].isoformat() if posts else today)]
    urls += [(SITE + p["url"], p["date"].isoformat()) for p in posts]
    (ROOT / "public" / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{e(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n", encoding="utf-8")
    nf = """<div class="col" style="padding:40px 0 60px">
<p class="kicker">Error 404</p>
<h1>This page isn't here</h1>
<p class="dek">The link may be old or mistyped. Try one of these instead:</p>
<ul class="plist" style="border-top:1px solid var(--line)">
<li><a class="pl" href="/">Home</a><p class="ps">Research, work, career and contact.</p></li>
<li><a class="pl" href="/blog/">Blog</a><p class="ps">Notes on technology, health and society.</p></li>
<li><a class="pl" href="/#book">Book a meeting</a><p class="ps">A 30-minute video call.</p></li>
</ul></div>"""
    (ROOT / "public" / "404.html").write_text(
        page(f"Page not found | {AUTHOR}", "This page could not be found.", "/404", nf, current="", robots='<meta name="robots" content="noindex">\n'),
        encoding="utf-8")
    print(f"built {len(posts)} post(s) into {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
