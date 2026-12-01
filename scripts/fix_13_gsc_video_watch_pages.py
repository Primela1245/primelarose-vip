"""
Fix all 13 exact Google Search Console 'Video isn't on a watch page' URLs
and apply the Permanent 5-Surface Pure Specialist Split Meta:
  - 11 Web/AI-SEO & 4K Image pages -> pure Web/AI or Image specialist pages (ZERO competing <video> / VideoObject)
  - index.html -> replace static <video> tags in homepage cards with click-to-play lazy poster cards (ZERO raw <video> tags for Googlebot to misclassify as a broken watch page, 100% playback intact for humans!)
  - /blog/vice-city-six-stars-gta6-lucia-ai-girl-singer-2026/ -> pure YouTube-style Video Watch Page (single centered theater <video> player taking 75%+ of viewport, ZERO competing side-by-side lookbook card, pure VideoObject JSON-LD without embedUrl)
"""
import json
import re
from pathlib import Path

REPO = Path(r"C:\Users\prime\.gemini\antigravity\scratch\primelarose-vip")

WEB_OR_IMAGE_SLUGS = {
    "douyin-glass-skin-macro-closeup-manhua-lashes-braces-2026": "image-lookbook",
    "milla-sofia-vs-primela-rose-4k-virtual-models-2026": "web-ai",
    "abg-aesthetic-outfits-asian-baby-girl-lookbook": "image-lookbook",
    "best-fanvue-ai-models-virtual-creators-ranked": "web-ai",
    "most-realistic-ai-girls-virtual-influencers-models-ranked": "web-ai",
    "how-fanvue-works-primela-rose-vip-vault-review": "web-ai",
    "hot-ai-girls-most-realistic-ai-models-2026": "web-ai",
    "emily-pellegrini-vs-primela-rose-ai-girl": "web-ai",
    "best-asian-fanvue-models-abg-ai-creators": "image-lookbook",
    "black-spider-girl-symbiote-cosplay-braces-superhero-lookbook": "image-lookbook",
    "ai-douyin-girlfriend-park-windswept-braces-smile-lookbook": "image-lookbook",
}

PURE_VIDEO_SLUGS = [
    "vice-city-six-stars-gta6-lucia-ai-girl-singer-2026",
]


def convert_to_pure_web_or_image(slug: str, page_type: str):
    p = REPO / "blog" / slug / "index.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Tag <html> with data-page-type so future scripts never re-inject <video>
    if "data-page-type=" in txt[:300]:
        txt = re.sub(r'data-page-type="[^"]*"', f'data-page-type="{page_type}"', txt, count=1)
    else:
        txt = txt.replace('<html lang="en"', f'<html lang="en" data-page-type="{page_type}"', 1)

    # 2. Switch OpenGraph & Twitter card from video.other/player to article/summary_large_image
    txt = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="article">', txt)
    txt = re.sub(r'\s*<meta property="og:video[^"]*"[^>]*>', "", txt)
    txt = re.sub(r'\s*<meta name="twitter:player[^"]*"[^>]*>', "", txt)
    txt = re.sub(r'<meta name="twitter:card" content="[^"]*">', '<meta name="twitter:card" content="summary_large_image">', txt)

    # 3. Clean JSON-LD: Remove VideoObject completely and remove "video" reference inside BlogPosting
    ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', txt, flags=re.S)
    kept_blocks = []
    for raw in ld_blocks:
        try:
            data = json.loads(raw.strip())
        except Exception:
            continue
        t = data.get("@type")
        if t == "VideoObject":
            continue
        if isinstance(data, dict) and "video" in data:
            data.pop("video", None)
        kept_blocks.append(data)

    txt = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", txt, flags=re.S)
    new_ld = "\n".join(
        f'  <script type="application/ld+json">{json.dumps(b, ensure_ascii=False, separators=(",", ":"))}</script>'
        for b in kept_blocks
    )
    txt = txt.replace("</head>", "\n" + new_ld + "\n</head>", 1)

    # 4. Remove the <div id="watch-video"> block inside #hero-media-stage and center the 4K Hero Portrait cleanly
    txt = re.sub(
        r'<div class="glass-card rounded-3xl overflow-hidden border-2 border-rose-500/40 mx-auto w-full max-w-\[420px\] shadow-2xl" id="watch-video">[\s\S]*?(?=<figure class="glass-card)',
        "",
        txt,
        count=1,
    )
    # Remove any stray <video>...</video> blocks on this non-video specialist page
    txt = re.sub(r'<video\b[\s\S]*?</video>', "", txt, flags=re.I)

    # Convert 2-column grid into crisp centered 1-column 4K Hero Portrait stage + direct link to Pure Video Watch Page
    txt = txt.replace(
        '<div class="my-6 grid grid-cols-1 md:grid-cols-2 gap-6 items-start" id="hero-media-stage">',
        '<div class="my-6 flex flex-col items-center gap-4" id="hero-media-stage">',
    )
    watch_cta = (
        '\n      <div class="w-full max-w-[420px] text-center">'
        '<a href="/blog/vice-city-six-stars-gta6-lucia-ai-girl-singer-2026/" '
        'class="inline-flex items-center justify-center gap-2 w-full px-5 py-3 rounded-2xl bg-white/5 hover:bg-rose-500/15 border border-white/15 hover:border-rose-500/40 text-xs font-bold text-rose-300 hover:text-white transition">'
        '▶ Watch Dedicated 60fps Video Watch Page →</a></div>'
    )
    if "Watch Dedicated 60fps Video Watch Page" not in txt:
        txt = txt.replace("</figure>", "</figure>" + watch_cta, 1)

    p.write_text(txt, encoding="utf-8")
    v_cnt = len(re.findall(r"<video\b", txt, re.I))
    vo_cnt = len(re.findall(r"VideoObject", txt))
    print(f"[PURE {page_type.upper()}] {slug} -> <video>={v_cnt}, VideoObject={vo_cnt}")


def convert_to_pure_video_watch_page(slug: str):
    p = REPO / "blog" / slug / "index.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Tag <html> as pure video-watch
    if "data-page-type=" in txt[:300]:
        txt = re.sub(r'data-page-type="[^"]*"', 'data-page-type="video-watch"', txt, count=1)
    else:
        txt = txt.replace('<html lang="en"', '<html lang="en" data-page-type="video-watch"', 1)

    # 2. Clean JSON-LD: Keep ONLY pure VideoObject (NO embedUrl!) + BreadcrumbList so Googlebot-Video sees an unambiguous Watch Page
    ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', txt, flags=re.S)
    kept_blocks = []
    for raw in ld_blocks:
        try:
            data = json.loads(raw.strip())
        except Exception:
            continue
        t = data.get("@type")
        if t == "VideoObject":
            data.pop("embedUrl", None)  # NEVER set embedUrl on first-party MP4 watch pages!
            data["mainEntityOfPage"] = {"@type": "WebPage", "@id": f"https://primelarose.com/blog/{slug}/"}
            kept_blocks.append(data)
        elif t == "BreadcrumbList":
            kept_blocks.append(data)

    txt = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", txt, flags=re.S)
    new_ld = "\n".join(
        f'  <script type="application/ld+json">{json.dumps(b, ensure_ascii=False, separators=(",", ":"))}</script>'
        for b in kept_blocks
    )
    txt = txt.replace("</head>", "\n" + new_ld + "\n</head>", 1)

    # 3. Remove competing side-by-side <figure id="primary-4k-photo"> so the Theater <video> Player is 100% the hero above the fold!
    txt = re.sub(r'\s*<figure[^>]*id="primary-4k-photo"[\s\S]*?</figure>', "", txt, count=1)
    txt = txt.replace(
        '<div class="my-6 grid grid-cols-1 md:grid-cols-2 gap-6 items-start" id="hero-media-stage">',
        '<div class="my-6 flex flex-col items-center" id="hero-media-stage">',
    )
    txt = txt.replace(
        'max-w-[420px] shadow-2xl" id="watch-video"',
        'max-w-[520px] shadow-2xl" id="watch-video"',
    )

    p.write_text(txt, encoding="utf-8")
    v_cnt = len(re.findall(r"<video\b", txt, re.I))
    vo_cnt = len(re.findall(r"VideoObject", txt))
    has_embed = '"embedUrl"' in txt
    has_photo = 'id="primary-4k-photo"' in txt
    print(f"[PURE VIDEO-WATCH] {slug} -> <video>={v_cnt}, VideoObject={vo_cnt}, embedUrl={has_embed}, competingPhoto={has_photo}")


def fix_homepage_lazy_videos():
    p = REPO / "index.html"
    txt = p.read_text(encoding="utf-8")

    # Replace static <video ... src="URL" ... poster="POSTER" ...>...</video> with lightweight click-to-play poster card
    # so Googlebot NEVER mistakes the gallery homepage (https://primelarose.com/) for a broken video watch page!
    def repl_video(m):
        block = m.group(0)
        m_src = re.search(r'src="([^"]+\.mp4)"', block)
        m_poster = re.search(r'poster="([^"]+)"', block)
        m_title = re.search(r'title="([^"]*)"', block)
        src = m_src.group(1) if m_src else ""
        poster = m_poster.group(1) if m_poster else "/assets/avatar.jpg"
        title = m_title.group(1) if m_title else "Primela Rose 60fps Video Reel"
        return (
            f'<div class="lazy-video-poster relative w-full h-full cursor-pointer group" '
            f'data-lazy-video="{src}" data-lazy-poster="{poster}" data-lazy-title="{title}" '
            f'onclick="playLazyReel(this)">'
            f'<img src="{poster}" alt="{title}" width="1080" height="1920" loading="lazy" class="w-full h-full object-cover block">'
            f'<div class="absolute inset-0 bg-black/25 group-hover:bg-black/10 transition flex items-center justify-center">'
            f'<span class="w-14 h-14 rounded-full bg-rose-600/90 text-white flex items-center justify-center text-xl shadow-xl group-hover:scale-110 transition">▶</span>'
            f'</div></div>'
        )

    new_txt, n = re.subn(r"<video\b[\s\S]*?</video>", repl_video, txt, flags=re.I)

    lazy_js = """
  <script>
    function playLazyReel(el) {
      var src = el.getAttribute('data-lazy-video');
      var poster = el.getAttribute('data-lazy-poster');
      var title = el.getAttribute('data-lazy-title') || 'Primela Rose 60fps Video';
      if (!src) return;
      var v = document.createElement('video');
      v.src = src;
      v.poster = poster;
      v.title = title;
      v.controls = true;
      v.autoplay = true;
      v.playsInline = true;
      v.className = 'w-full h-full object-cover block';
      el.parentNode.replaceChild(v, el);
    }
  </script>
"""
    if "function playLazyReel(" not in new_txt:
        new_txt = new_txt.replace("</body>", lazy_js + "\n</body>", 1)

    p.write_text(new_txt, encoding="utf-8")
    print(f"[HOMEPAGE] Replaced {n} static <video> tags on index.html with click-to-play lazy poster cards (remaining <video>={len(re.findall(r'<video\\b', new_txt, re.I))}).")


if __name__ == "__main__":
    for slug, ptype in WEB_OR_IMAGE_SLUGS.items():
        convert_to_pure_web_or_image(slug, ptype)
    for slug in PURE_VIDEO_SLUGS:
        convert_to_pure_video_watch_page(slug)
    fix_homepage_lazy_videos()
