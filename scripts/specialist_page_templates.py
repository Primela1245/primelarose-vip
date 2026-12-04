"""
Permanent 5-Surface Pure Specialist HTML Generator for https://primelarose.com (Day 52+ Forever Meta).

Every daily "0" run publishes 6 pure, single-purpose specialist pages so Googlebot NEVER gets confused:
  1. Web SEO + AI-SEO Buyer Comparison  -> render_web_ai_page(..., badge=...)          [data-page-type="web-ai"]
  2. AI-SEO + Web SEO Question Pillar   -> render_web_ai_page(..., badge=...)          [data-page-type="web-ai"]
  3. Google Images Pure 4K Lookbook     -> render_image_lookbook_page(...)             [data-page-type="image-lookbook"]
  4. Google Video Pure Watch Page #1    -> render_video_watch_page(...)                [data-page-type="video-watch"]
  5. Google Video Pure Watch Page #2    -> render_video_watch_page(...)                [data-page-type="video-watch"]
  6. Google News & Discover 16:9 Pulse  -> render_news_discover_page(...)              [data-page-type="news-discover"]
"""
import html as html_mod
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageFilter

SITE = "https://primelarose.com"


def build_discover_16x9_hero(portrait_src: Path, out_jpg: Path) -> tuple[int, int]:
    """
    Create a crisp 1200x675 (16:9) Google Discover / News Hero image from a vertical portrait
    using a soft blurred ambient backdrop behind the uncropped full portrait so Google Discover
    gets its mandatory >=1200px wide landscape hero without ever cropping her head!
    """
    w_out, h_out = 1200, 675
    with Image.open(portrait_src) as im:
        im = im.convert("RGB")
        # Ambient blurred full-bleed background
        bg = im.resize((w_out, h_out), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=28))
        # Darken ambient slightly for studio contrast
        bg = Image.eval(bg, lambda px: int(px * 0.48))
        # Fit crisp uncropped portrait cleanly centered at full 675px height
        pw, ph = im.size
        scale = h_out / float(ph)
        nw = max(1, int(round(pw * scale)))
        fg = im.resize((nw, h_out), Image.Resampling.LANCZOS)
        x_off = (w_out - nw) // 2
        bg.paste(fg, (x_off, 0))
        out_jpg.parent.mkdir(parents=True, exist_ok=True)
        bg.save(out_jpg, "JPEG", quality=90, optimize=True, progressive=True)
    return w_out, h_out


def _head_shell(title: str, desc: str, keywords: str, slug: str, og_type: str, og_image: str,
                img_w: int, img_h: int, page_type: str, json_ld_list: list[dict],
                extra_meta: str = "") -> str:
    url = f"{SITE}/blog/{slug}/"
    t_esc = html_mod.escape(title)
    d_esc = html_mod.escape(desc)
    k_esc = html_mod.escape(keywords)
    ld_html = "\n".join(
        f'  <script type="application/ld+json">{json.dumps(obj, ensure_ascii=False, separators=(",", ":"))}</script>'
        for obj in json_ld_list
    )
    return f"""<!DOCTYPE html>
<html lang="en" data-page-type="{page_type}" class="scroll-smooth">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t_esc}</title>
  <meta name="description" content="{d_esc}">
  <meta name="keywords" content="{k_esc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:title" content="{t_esc}">
  <meta property="og:description" content="{d_esc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:image:width" content="{img_w}">
  <meta property="og:image:height" content="{img_h}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{t_esc}">
  <meta name="twitter:description" content="{d_esc}">
  <meta name="twitter:image" content="{og_image}">
{extra_meta}  <link rel="icon" type="image/jpeg" href="/assets/favicon.jpg">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <meta name="googlebot" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      theme: {{
        extend: {{
          fontFamily: {{ sans: ['"Plus Jakarta Sans"', 'sans-serif'], display: ['"Outfit"', 'sans-serif'] }},
          colors: {{ rose: {{ 400: '#fb7185', 500: '#f43f5e', 600: '#e11d48' }}, dark: {{ 950: '#050508', 900: '#09090f', 800: '#11111c' }} }}
        }}
      }}
    }}
  </script>
  <style>
    body {{ background-color: #050508; color: #f3f4f6; margin: 0; overflow-x: hidden; }}
    .glass-nav {{ background: rgba(9, 9, 15, 0.82); backdrop-filter: blur(20px); border-bottom: 1px solid rgba(255,255,255,0.08); }}
    .glass-card {{ background: linear-gradient(165deg, rgba(22,22,35,0.88) 0%, rgba(12,12,20,0.95) 100%); border: 1px solid rgba(255,255,255,0.1); }}
    .neon-glow {{ box-shadow: 0 0 32px -6px rgba(244, 63, 94, 0.65); }}
  </style>
{ld_html}
</head>
<body class="relative selection:bg-rose-500 selection:text-white pb-24">
  <header class="sticky top-0 z-40 glass-nav">
    <div class="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between gap-2">
      <a href="/" class="flex items-center gap-2.5 text-white font-display font-extrabold text-base sm:text-lg">
        <img src="{SITE}/assets/avatar.jpg" alt="Primela Rose Official" class="w-9 h-9 rounded-full object-cover border-2 border-rose-500">
        <span>Primela Rose <span class="text-rose-500">🌸</span></span>
      </a>
      <div class="flex items-center gap-2 sm:gap-4 text-xs sm:text-sm font-semibold">
        <a href="/blog/" class="px-3 py-1.5 rounded-full bg-white/5 hover:bg-white/10 border border-white/10 text-gray-200">📝 All Guides</a>
        <a href="https://fanvue.com/primelarose" target="_blank" rel="noopener noreferrer" class="px-4 py-2 rounded-full bg-gradient-to-r from-rose-600 to-pink-600 text-white font-bold neon-glow">🔓 VIP Vault ($9.99)</a>
      </div>
    </div>
  </header>"""


def _fanvue_bar() -> str:
    return """    <div data-fanvue-cta="above-fold-bar" class="my-6 p-4 sm:p-5 rounded-2xl bg-gradient-to-r from-rose-600/20 via-pink-600/15 to-purple-600/20 border border-rose-500/40 flex flex-col sm:flex-row items-center justify-between gap-4">
      <div>
        <p class="text-sm font-display font-bold text-white">🔓 Unlock 100+ Exclusive Full-Body 4K Sets &amp; Extended HD Videos</p>
        <p class="text-xs text-gray-300 mt-0.5">Flat $9.99/month on Primela Rose’s Official Fanvue VIP Vault — zero $40 PPV DM upsells.</p>
      </div>
      <a href="https://fanvue.com/primelarose" target="_blank" rel="noopener noreferrer" class="px-5 py-2.5 rounded-full bg-rose-600 hover:bg-rose-500 text-white text-xs sm:text-sm font-extrabold whitespace-nowrap shadow-lg">Unlock VIP Vault →</a>
    </div>"""


def _footer() -> str:
    return """  <footer class="max-w-5xl mx-auto px-4 mt-16 pt-8 border-t border-white/10 text-center text-xs text-gray-500 space-y-2">
    <p>© 2026 Primela Rose (<a href="/" class="text-rose-400 hover:underline">primelarose.com</a>) • <a href="/about/" class="text-gray-400 hover:underline">About</a> • <a href="/blog/" class="text-gray-400 hover:underline">Archive</a> • <a href="/privacy/" class="text-gray-400 hover:underline">Privacy &amp; AI Disclosure</a></p>
    <p class="text-[11px] text-gray-500">Primela Rose is an original virtual artist &amp; AI-assisted fashion/music creative project.</p>
  </footer>
</body>
</html>"""


def render_web_ai_page(slug: str, title: str, h1: str, desc: str, keywords: str, badge: str,
                       pub_iso: str, pub_human: str, hero_img_abs: str, img_w: int, img_h: int,
                       direct_answer: str, table_headers: list[str], table_rows: list[list[str]],
                       sections: list[tuple[str, str]], faqs: list[tuple[str, str]],
                       video_watch_link: str) -> str:
    """Surface 1 & 2: Pure Web SEO + AI-SEO Pillar (Article + FAQPage ONLY — ZERO <video> / VideoObject)."""
    url = f"{SITE}/blog/{slug}/"
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": h1,
            "description": desc,
            "image": [hero_img_abs],
            "datePublished": pub_iso,
            "dateModified": pub_iso,
            "author": {"@type": "Person", "name": "Primela Rose", "url": f"{SITE}/"},
            "publisher": {"@type": "Organization", "name": "Primela Rose Official", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/avatar.jpg"}},
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "keywords": keywords,
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faqs
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Primela Rose", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "2026 Guides", "item": f"{SITE}/blog/"},
                {"@type": "ListItem", "position": 3, "name": h1, "item": url},
            ],
        },
    ]
    ths = "".join(f'<th class="py-3.5 px-4 border-b border-white/10 font-bold">{html_mod.escape(th)}</th>' for th in table_headers)
    trs = "".join(
        '<tr class="hover:bg-white/[0.02]">'
        + f'<td class="py-3.5 px-4 font-bold text-white">{html_mod.escape(r[0])}</td>'
        + "".join(f'<td class="py-3.5 px-4 text-gray-300">{html_mod.escape(c)}</td>' for c in r[1:])
        + "</tr>"
        for r in table_rows
    )
    secs = "\n".join(
        f'<section class="glass-card rounded-3xl p-6 sm:p-8"><h2 class="text-xl sm:text-2xl font-display font-bold text-white mb-3">{html_mod.escape(st)}</h2><p class="text-sm sm:text-base text-gray-300 leading-relaxed">{sb}</p></section>'
        for st, sb in sections
    )
    faq_html = "\n".join(
        f'<div class="p-5 rounded-2xl glass-card"><h3 class="font-display font-bold text-white text-base mb-2"><span class="text-rose-400">Q.</span> {html_mod.escape(q)}</h3><p class="text-sm text-gray-300 leading-relaxed">{html_mod.escape(a)}</p></div>'
        for q, a in faqs
    )
    return _head_shell(title, desc, keywords, slug, "article", hero_img_abs, img_w, img_h, "web-ai", ld) + f"""
  <article class="max-w-4xl mx-auto px-4 py-8">
    <div class="mb-3 flex flex-wrap items-center gap-2 text-xs font-bold uppercase tracking-wider text-rose-400">
      <a href="/blog/" class="px-3 py-1 rounded-full bg-white/5 border border-white/10 text-gray-300">← All Guides</a>
      <span class="px-3 py-1 rounded-full bg-rose-500/15 border border-rose-500/30">{html_mod.escape(badge)}</span>
      <time datetime="{pub_iso[:10]}" class="text-gray-400">{html_mod.escape(pub_human)}</time>
    </div>
    <h1 class="text-2xl sm:text-4xl font-display font-extrabold text-white leading-tight mb-6">{html_mod.escape(h1)}</h1>

    <blockquote class="glass-card rounded-3xl p-6 border-l-4 border-rose-500 mb-6 text-sm sm:text-base text-gray-200 leading-relaxed">
      <div class="text-xs font-extrabold uppercase tracking-wider text-rose-400 mb-2">✨ Quick Summary</div>
      {html_mod.escape(direct_answer)}
    </blockquote>

    {_fanvue_bar()}

    <figure class="glass-card rounded-3xl overflow-hidden max-w-[440px] mx-auto my-6">
      <img id="primary-lookbook-image" src="{hero_img_abs}" alt="{html_mod.escape(h1)} — Primela Rose (@primelarose)" width="{img_w}" height="{img_h}" fetchpriority="high" class="w-full h-auto block">
      <figcaption class="px-4 py-3 text-xs text-gray-300 text-center flex items-center justify-between gap-2">
        <span>📸 Official 4K Reference Portrait</span>
        <a href="{video_watch_link}" class="text-rose-400 font-bold hover:underline">▶ Watch 60fps Video →</a>
      </figcaption>
    </figure>

    <div class="glass-card rounded-3xl overflow-hidden my-8 overflow-x-auto">
      <table class="w-full text-left text-xs sm:text-sm">
        <thead class="bg-white/5 text-rose-300 uppercase text-xs"><tr>{ths}</tr></thead>
        <tbody class="divide-y divide-white/10">{trs}</tbody>
      </table>
    </div>

    <div class="space-y-6">{secs}</div>

    <section class="mt-12 pt-8 border-t border-white/10">
      <h2 class="text-2xl font-display font-bold text-white mb-5">Frequently Asked Questions</h2>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">{faq_html}</div>
    </section>
  </article>
""" + _footer()


def render_image_lookbook_page(slug: str, title: str, h1: str, desc: str, keywords: str, badge: str,
                               pub_iso: str, pub_human: str, hero_img_abs: str, img_w: int, img_h: int,
                               caption_notes: str, specs: list[tuple[str, str]], video_watch_link: str) -> str:
    """Surface 3: Pure Google Images 4K Lookbook Page (ImageObject + WebPage ONLY — ZERO <video> / VideoObject)."""
    url = f"{SITE}/blog/{slug}/"
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "ImageObject",
            "@id": f"{url}#primaryimage",
            "contentUrl": hero_img_abs,
            "url": hero_img_abs,
            "name": h1,
            "caption": f"{h1} — Uncropped 4K Portrait of Primela Rose (@primelarose)",
            "description": desc,
            "width": img_w,
            "height": img_h,
            "encodingFormat": "image/jpeg" if hero_img_abs.endswith(".jpg") else "image/png",
            "isFamilyFriendly": True,
            "representativeOfPage": True,
            "creditText": "Primela Rose (@primelarose)",
            "copyrightNotice": "© 2026 Primela Rose (primelarose.com)",
            "license": f"{SITE}/",
            "acquireLicensePage": "https://fanvue.com/primelarose",
            "creator": {"@type": "Person", "name": "Primela Rose", "url": f"{SITE}/"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Primela Rose", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "4K Lookbook Gallery", "item": f"{SITE}/blog/ai-girl-photo-full-body-4k-portraits/"},
                {"@type": "ListItem", "position": 3, "name": h1, "item": url},
            ],
        },
    ]
    spec_rows = "".join(
        f'<div class="p-4 rounded-2xl bg-white/[0.03] border border-white/10"><div class="text-[11px] uppercase tracking-wider text-rose-400 font-bold">{html_mod.escape(k)}</div><div class="text-sm text-white font-semibold mt-1">{html_mod.escape(v)}</div></div>'
        for k, v in specs
    )
    return _head_shell(title, desc, keywords, slug, "website", hero_img_abs, img_w, img_h, "image-lookbook", ld) + f"""
  <main class="max-w-4xl mx-auto px-4 py-8">
    <div class="mb-3 flex flex-wrap items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-400">
      <a href="/blog/ai-girl-photo-full-body-4k-portraits/" class="px-3 py-1 rounded-full bg-white/5 border border-white/10 text-gray-300">← Full 4K Lookbook Archive</a>
      <span class="px-3 py-1 rounded-full bg-emerald-500/15 border border-emerald-500/30">{html_mod.escape(badge)}</span>
      <time datetime="{pub_iso[:10]}" class="text-gray-400">{html_mod.escape(pub_human)}</time>
    </div>
    <h1 class="text-2xl sm:text-4xl font-display font-extrabold text-white leading-tight mb-6">{html_mod.escape(h1)}</h1>

    <figure class="glass-card rounded-3xl overflow-hidden border-2 border-emerald-500/35 max-w-[560px] mx-auto shadow-2xl" id="primary-4k-photo">
      <div class="px-4 py-2.5 bg-dark-900 border-b border-white/10 flex items-center justify-between text-xs font-bold">
        <span class="text-emerald-300">📸 NATIVE UNCROPPED 4K LOOKBOOK ({img_w}×{img_h})</span>
        <a href="{hero_img_abs}" target="_blank" rel="noopener" class="text-rose-400 hover:underline">Open Full 4K ↗</a>
      </div>
      <a href="{hero_img_abs}" target="_blank" rel="noopener" class="block bg-dark-950">
        <img id="primary-lookbook-image" src="{hero_img_abs}" alt="{html_mod.escape(h1)} — Full-Body Uncropped 4K Photo of Primela Rose (@primelarose)" title="{html_mod.escape(h1)}" width="{img_w}" height="{img_h}" fetchpriority="high" loading="eager" class="w-full h-auto block">
      </a>
      <figcaption class="p-4 text-sm text-gray-200 leading-relaxed border-t border-white/10">{html_mod.escape(caption_notes)}</figcaption>
    </figure>

    <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 my-6">{spec_rows}</div>
    {_fanvue_bar()}
    <div class="text-center mt-6">
      <a href="{video_watch_link}" class="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-white/5 hover:bg-rose-500/20 border border-white/15 text-sm font-bold text-rose-300">▶ Watch Matching 60fps Video on Dedicated Watch Page →</a>
    </div>
  </main>
""" + _footer()


def render_video_watch_page(slug: str, title: str, h1: str, desc: str, keywords: str, badge: str,
                            pub_iso: str, pub_human: str, video_abs: str, poster_abs: str,
                            duration_sec: int, transcript_or_notes: str, lookbook_link: str,
                            vid_w: int = 1080, vid_h: int = 1920) -> str:
    """Surface 4: Pure YouTube-Style Google Video Watch Page (Video player FIRST at top of <main>, <180 words, 0 <article>, 0 competing photos, VideoObject ONLY — NO embedUrl!)."""
    url = f"{SITE}/blog/{slug}/"
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "VideoObject",
            "@id": f"{url}#video",
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "name": h1,
            "description": desc,
            "thumbnailUrl": [poster_abs],
            "uploadDate": pub_iso,
            "duration": f"PT{max(1, int(duration_sec))}S",
            "width": int(vid_w),
            "height": int(vid_h),
            "isFamilyFriendly": True,
            "contentUrl": video_abs,
            "encodingFormat": "video/mp4",
            "inLanguage": "en-US",
            "potentialAction": {"@type": "WatchAction", "target": url},
            "publisher": {"@type": "Organization", "name": "Primela Rose Official", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/avatar.jpg"}},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Primela Rose", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "60fps Video Watch Pages", "item": f"{SITE}/blog/?surface=video-watch"},
                {"@type": "ListItem", "position": 3, "name": h1, "item": url},
            ],
        },
    ]
    extra_meta = (
        f'  <meta property="og:video" content="{video_abs}">\n'
        f'  <meta property="og:video:secure_url" content="{video_abs}">\n'
        f'  <meta property="og:video:type" content="video/mp4">\n'
        f'  <meta property="og:video:width" content="{int(vid_w)}">\n'
        f'  <meta property="og:video:height" content="{int(vid_h)}">\n'
    )
    return _head_shell(title, desc, keywords, slug, "video.other", poster_abs, int(vid_w), int(vid_h), "video-watch", ld, extra_meta) + f"""
  <main class="max-w-5xl mx-auto px-3 sm:px-6 pt-4 pb-12">
    <!-- PURE YOUTUBE-STYLE DARK THEATER VIDEO STAGE (FIRST ABOVE-THE-FOLD ELEMENT — 75%+ VIEWPORT DOMINANCE) -->
    <section id="watch-video" class="w-full rounded-2xl sm:rounded-3xl overflow-hidden bg-black border border-white/15 shadow-2xl">
      <div class="w-full bg-black flex items-center justify-center" style="min-height:min(74vh,720px);">
        <video
          id="watch-native-video"
          controls
          playsinline
          webkit-playsinline
          preload="metadata"
          width="{int(vid_w)}"
          height="{int(vid_h)}"
          src="{video_abs}"
          poster="{poster_abs}"
          title="{html_mod.escape(h1)}"
          aria-label="{html_mod.escape(h1)}"
          class="block mx-auto bg-black"
          style="max-height:74vh;height:min(74vh,720px);width:auto;max-width:100%;object-fit:contain;">
          <source src="{video_abs}" type="video/mp4">
        </video>
      </div>
    </section>

    <div class="mt-4 space-y-4">
      <div class="flex flex-wrap items-center gap-2 text-xs font-bold uppercase tracking-wider text-rose-400">
        <span class="px-2.5 py-1 rounded-full bg-rose-500/15 border border-rose-500/30">{html_mod.escape(badge)}</span>
        <time datetime="{pub_iso[:10]}" class="text-gray-400">{html_mod.escape(pub_human)}</time>
        <span class="text-gray-500">•</span>
        <span class="text-gray-400">{max(1, int(duration_sec))}s HD Video</span>
      </div>
      <h1 class="text-xl sm:text-3xl font-display font-extrabold text-white leading-tight">{html_mod.escape(h1)}</h1>

      <div class="glass-card rounded-2xl p-4 sm:p-5 text-sm text-gray-300 leading-relaxed">
        <p>{transcript_or_notes}</p>
      </div>

      <div data-fanvue-cta="watch-bar" class="p-4 rounded-2xl bg-gradient-to-r from-rose-600/20 via-pink-600/15 to-purple-600/20 border border-rose-500/40 flex flex-col sm:flex-row items-center justify-between gap-3">
        <p class="text-xs sm:text-sm font-display font-bold text-white">🔓 Watch Extended Uncut HD Videos &amp; 100+ 4K Sets ($9.99/Mo Flat — Zero PPV Locks)</p>
        <a href="https://fanvue.com/primelarose" target="_blank" rel="noopener noreferrer" class="px-5 py-2 rounded-full bg-rose-600 hover:bg-rose-500 text-white text-xs font-extrabold whitespace-nowrap shadow-lg">Unlock VIP Vault →</a>
      </div>

      <nav class="pt-2 flex flex-wrap items-center gap-3 text-xs font-bold">
        <a href="/blog/?surface=video-watch" class="px-3.5 py-2 rounded-full bg-white/5 hover:bg-white/10 border border-white/10 text-gray-200">← All 60fps Videos</a>
        <a href="{lookbook_link}" class="px-3.5 py-2 rounded-full bg-white/5 hover:bg-emerald-500/20 border border-white/10 text-emerald-300">📸 4K Lookbook Archive →</a>
        <a href="/about/" class="px-3.5 py-2 rounded-full bg-white/5 hover:bg-rose-500/20 border border-white/10 text-rose-300">✨ Official Bio &amp; Music →</a>
      </nav>
    </div>
  </main>
""" + _footer()


def render_news_discover_page(slug: str, title: str, h1: str, desc: str, keywords: str,
                              pub_iso: str, pub_human: str, wide_hero_abs: str,
                              dateline: str, lead_summary: str, paragraphs: list[tuple[str, str]],
                              related_links: list[tuple[str, str]]) -> str:
    """Surface 5: Pure Google News & Discover Pulse Article (NewsArticle JSON-LD + 1200x675 16:9 wide hero — ZERO <video>)."""
    url = f"{SITE}/blog/{slug}/"
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "NewsArticle",
            "headline": h1[:110],
            "description": desc,
            "image": [wide_hero_abs],
            "datePublished": pub_iso,
            "dateModified": pub_iso,
            "author": [{"@type": "Person", "name": "Primela Rose Editorial Desk", "url": f"{SITE}/"}],
            "publisher": {"@type": "Organization", "name": "Primela Rose Official", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/avatar.jpg"}},
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "articleSection": "Virtual Influencers & AI Creator News",
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Primela Rose", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "2026 Creator News", "item": f"{SITE}/blog/"},
                {"@type": "ListItem", "position": 3, "name": h1, "item": url},
            ],
        },
    ]
    body_secs = "\n".join(
        f'<section class="space-y-2"><h2 class="text-xl sm:text-2xl font-display font-bold text-white">{html_mod.escape(sh)}</h2><p class="text-sm sm:text-base text-gray-300 leading-relaxed">{sp}</p></section>'
        for sh, sp in paragraphs
    )
    rel_html = "".join(
        f'<a href="{href}" class="block p-3.5 rounded-2xl bg-white/[0.03] hover:bg-rose-500/15 border border-white/10 text-xs sm:text-sm font-bold text-gray-200 hover:text-white transition">{html_mod.escape(lbl)} →</a>'
        for href, lbl in related_links
    )
    return _head_shell(title, desc, keywords, slug, "article", wide_hero_abs, 1200, 675, "news-discover", ld) + f"""
  <article class="max-w-4xl mx-auto px-4 py-8">
    <div class="mb-3 flex flex-wrap items-center gap-2 text-xs font-bold uppercase tracking-wider text-sky-400">
      <a href="/blog/" class="px-3 py-1 rounded-full bg-white/5 border border-white/10 text-gray-300">← News &amp; Guides</a>
      <span class="px-3 py-1 rounded-full bg-sky-500/15 border border-sky-500/30">📰 2026 AI CREATOR &amp; COSPLAY NEWS</span>
      <time datetime="{pub_iso[:10]}" class="text-gray-400">{html_mod.escape(pub_human)}</time>
    </div>
    <h1 class="text-2xl sm:text-4xl font-display font-extrabold text-white leading-tight mb-4">{html_mod.escape(h1)}</h1>
    <p class="text-base sm:text-lg text-gray-300 leading-relaxed mb-6"><strong class="text-white">{html_mod.escape(dateline)}</strong> — {html_mod.escape(lead_summary)}</p>

    <!-- GOOGLE DISCOVER MANDATORY 1200x675 (16:9) WIDE HERO IMAGE -->
    <figure class="glass-card rounded-3xl overflow-hidden border border-white/15 mb-8">
      <img id="primary-lookbook-image" src="{wide_hero_abs}" alt="{html_mod.escape(h1)}" width="1200" height="675" fetchpriority="high" loading="eager" class="w-full h-auto block">
      <figcaption class="px-4 py-2.5 text-xs text-gray-400 bg-dark-900 border-t border-white/10">Primela Rose Editorial Desk • {html_mod.escape(pub_human)} • 1200×675 High-Resolution Feature</figcaption>
    </figure>

    <div class="glass-card rounded-3xl p-6 sm:p-8 space-y-6">{body_secs}</div>

    {_fanvue_bar()}

    <section class="mt-8 space-y-3">
      <h2 class="text-lg font-display font-bold text-white">Related 2026 Reports &amp; Archives</h2>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">{rel_html}</div>
    </section>
  </article>
""" + _footer()
