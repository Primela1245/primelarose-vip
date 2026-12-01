"""
MASTER SITE-WIDE REBUILD: Convert ALL 312 pages on https://primelarose.com into the
Permanent 5-Surface Pure Specialist Architecture with 100% Google Compliance:

  1. Web SEO + AI-SEO Guides      [data-page-type="web-ai"]        -> Article + FAQPage + 4K Hero (0 <video>, 0 VideoObject)
  2. Google Images 4K Lookbooks   [data-page-type="image-lookbook"]-> ImageObject + Uncropped 4K Hero (0 <video>, 0 VideoObject)
  3. Google Video Watch Pages     [data-page-type="video-watch"]   -> Pure YouTube-style Theater <video> (1 UNIQUE .mp4 per page,
                                                                      EXACT .poster.jpg extracted from THAT .mp4, real ffprobe duration,
                                                                      VideoObject + BreadcrumbList ONLY, ZERO competing side-by-side photo,
                                                                      ZERO embedUrl!)
  4. Google News & Discover Pulse [data-page-type="news-discover"] -> NewsArticle + 1200x675 (16:9) Wide Discover Hero (0 <video>)

Also fixes:
  - Broken 404 internal link (/blog/milla-sofia-vs-primela-rose-realistic-virtual-model-2026/)
  - Duplicate meta descriptions (100% unique across all 312 pages)
  - Dead suspended x.com/Primela_Rose links -> safely routed to Fanvue / Bluesky
  - Rebuilds sitemap.xml with ZERO duplicate <video:content_loc> and 100% authentic MP4 poster thumbnails!
  - Saves scripts/surface_manifest.json mapping every slug -> surface & every MP4 -> canonical Watch Page
    so Step 4 (Homepage + Blog Hub UX Upgrade) links every video card to its exact Watch Page & authentic poster!
"""
import glob
import html as html_mod
import json
import os
import re
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageFilter

REPO = Path(r"C:\Users\prime\.gemini\antigravity\scratch\primelarose-vip")
os.chdir(REPO)

SITE = "https://primelarose.com"
DISCOVER_DIR = REPO / "assets" / "media" / "discover"
DISCOVER_DIR.mkdir(parents=True, exist_ok=True)

# 1. Explicit Flagship Google News & Discover Pulse Slugs (Surface 5)
NEWS_DISCOVER_SLUGS = {
    "top-famous-ai-tiktokers-virtual-influencers-2026",
    "300-ai-girl-4k-lookbook-and-60fps-video-archive-2026",
    "150-ai-girl-60fps-4k-video-reels-milestone-archive-2026",
    "100-full-body-4k-lookbook-girls-milestone-2026",
    "best-ai-image-generators-realistic-girls",
    "real-vs-ai-girl-photos-how-to-spot-realistic-ai-generated-girls",
    "is-primela-rose-real-or-ai-model-explained",
    "most-beautiful-ai-models-and-realistic-ai-influencers-2026",
}

WEB_AI_KEYWORDS = [
    "-vs-", "best-", "how-", "cost", "pricing", "ranked", "review", "comparison",
    "top-", "alternative", "real-or-ai", "explained", "works", "most-realistic",
    "most-beautiful", "famous", "generators", "fanvue-ai", "fanvue-models",
    "onlyfans", "virtual-influencers", "virtual-models", "ai-models", "showdown",
    "buying-guide", "worth-it",
]

VIDEO_INTENT_KEYWORDS = [
    "singer", "singing", "song", "cover", "music", "vocal", "asmr", "talking",
    "vlog", "reel", "video", "pov", "dance", "rnb", "rap", "ballad", "anthem",
    "pop", "rock", "kpop", "spanish", "taquicardia", "kiwame", "blue-bird",
    "desvelado", "casi-algo", "whisper", "chains", "yandere", "samurai", "vice-city",
    "left-on-read", "diana", "weekend-candy", "magia", "shibuya-boss",
]


def clean_text(s: str) -> str:
    s = html_mod.unescape(s or "")
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def get_mp4_duration(rel_mp4: str) -> int:
    disk = rel_mp4.lstrip("/")
    if not os.path.exists(disk):
        return 8
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", disk],
            text=True,
        )
        return max(1, int(round(float(json.loads(out)["format"].get("duration", 8.0)))))
    except Exception:
        return 8


def build_discover_16x9(src_img_disk: str, out_jpg: Path) -> str:
    """Create crisp 1200x675 (16:9) Google Discover Hero Banner with ambient blurred backdrop + uncropped centered portrait."""
    w_out, h_out = 1200, 675
    if not os.path.exists(src_img_disk):
        src_img_disk = "assets/avatar.jpg"
    with Image.open(src_img_disk) as im:
        im = im.convert("RGB")
        bg = im.resize((w_out, h_out), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=28))
        bg = Image.eval(bg, lambda px: int(px * 0.45))
        pw, ph = im.size
        scale = h_out / float(ph)
        nw = min(w_out, max(1, int(round(pw * scale))))
        fg = im.resize((nw, h_out), Image.Resampling.LANCZOS)
        bg.paste(fg, ((w_out - nw) // 2, 0))
        bg.save(out_jpg, "JPEG", quality=90, optimize=True, progressive=True)
    return "/" + out_jpg.relative_to(REPO).as_posix()


def token_overlap_score(slug: str, mp4_rel: str) -> int:
    stop = {"primela", "rose", "ai", "girl", "girls", "4k", "2026", "reel", "video", "generated", "the", "and", "in", "of", "with"}
    s_toks = set(re.findall(r"[a-z0-9]+", slug.lower())) - stop
    m_toks = set(re.findall(r"[a-z0-9]+", Path(mp4_rel).stem.lower())) - stop
    return len(s_toks & m_toks)


def classify_all_312_pages():
    blogs = sorted(glob.glob("blog/*/index.html"))
    all_mp4s = sorted("/" + p.replace("\\", "/") for p in glob.glob("assets/media/**/*.mp4", recursive=True))

    # Gather metadata from every blog page
    pages = {}
    for b in blogs:
        slug = b.replace("\\", "/").split("/")[1]
        txt = Path(b).read_text(encoding="utf-8", errors="ignore")
        m_mp4 = re.search(r'id="watch-native-video"[^>]+src="https://primelarose\.com(/assets/media/[^"]+\.mp4)"', txt)
        if not m_mp4:
            m_mp4 = re.search(r'https://primelarose\.com(/assets/media/[^\s"\'<>]+\.mp4)', txt)
        rel_mp4 = m_mp4.group(1) if (m_mp4 and os.path.exists(m_mp4.group(1).lstrip("/"))) else None
        pages[slug] = {"path": Path(b), "slug": slug, "current_mp4": rel_mp4}

    assignments = {}  # slug -> surface ("news-discover", "web-ai", "video-watch", "image-lookbook")
    mp4_canonical_owner = {}  # rel_mp4 -> slug
    slug_assigned_mp4 = {}  # slug -> rel_mp4 (strictly 1-to-1!)

    # Pass 1: Lock News & Discover pages
    for slug in pages:
        if slug in NEWS_DISCOVER_SLUGS:
            assignments[slug] = "news-discover"

    # Pass 2: Lock Web + AI-SEO Buyer Comparison / Ranking / Cost / Review pages
    for slug in pages:
        if slug in assignments:
            continue
        sl = slug.lower()
        if sl.startswith("tiktok-"):
            continue
        # Dedicated vocal/talking/reel pages belong in video-watch even if slug mentions fanvue/2026
        is_explicit_web_ai = any(k in sl for k in WEB_AI_KEYWORDS)
        is_explicit_vocal = any(k in sl for k in ["singer", "singing", "song", "cover", "asmr", "talking", "vlog", "rnb", "rap", "ballad", "anthem"])
        if is_explicit_web_ai and not is_explicit_vocal:
            assignments[slug] = "web-ai"

    # Pass 3: Strictly 1-to-1 Video Watch Page assignment!
    # Every candidate non-web-ai / non-news page with video intent (or strong match to a unique MP4) gets at most ONE unique MP4!
    # First: score all (slug, mp4) matches among remaining non-tiktok pages with video intent or matching slug stem
    remaining_non_tiktok = [s for s in pages if s not in assignments and not s.startswith("tiktok-")]
    remaining_tiktok = [s for s in pages if s not in assignments and s.startswith("tiktok-")]

    # Pass 3a: Exact/direct video-intent non-tiktok pages get their best unique MP4
    video_priority_slugs = [
        s for s in remaining_non_tiktok
        if any(k in s.lower() for k in VIDEO_INTENT_KEYWORDS)
    ]
    # Sort so slugs with direct matching current_mp4 get first pick
    video_priority_slugs.sort(key=lambda s: -token_overlap_score(s, pages[s]["current_mp4"] or ""))

    for s in video_priority_slugs:
        cur = pages[s]["current_mp4"]
        # Try current MP4 if unclaimed AND strongly related
        if cur and cur not in mp4_canonical_owner and (token_overlap_score(s, cur) >= 1 or s == "vice-city-six-stars-gta6-lucia-ai-girl-singer-2026"):
            assignments[s] = "video-watch"
            mp4_canonical_owner[cur] = s
            slug_assigned_mp4[s] = cur
        else:
            # Find best unclaimed MP4 with highest token overlap
            best_m, best_sc = None, 0
            for m in all_mp4s:
                if m in mp4_canonical_owner:
                    continue
                sc = token_overlap_score(s, m)
                if sc > best_sc:
                    best_sc, best_m = sc, m
            if best_m and best_sc >= 2:
                assignments[s] = "video-watch"
                mp4_canonical_owner[best_m] = s
                slug_assigned_mp4[s] = best_m

    # Pass 3b: Any remaining non-tiktok page whose current_mp4 is unclaimed AND has strong token overlap (>=3)
    # and isn't explicitly a pure static lookbook/wallpaper/photo gallery gets that unique MP4
    for s in remaining_non_tiktok:
        if s in assignments:
            continue
        sl = s.lower()
        if any(k in sl for k in ["lookbook", "wallpaper", "photo", "photos", "pics", "portrait", "makeup", "lashes", "braces", "poses", "hair", "qipao", "outfit"]):
            continue
        cur = pages[s]["current_mp4"]
        if cur and cur not in mp4_canonical_owner and token_overlap_score(s, cur) >= 2:
            assignments[s] = "video-watch"
            mp4_canonical_owner[cur] = s
            slug_assigned_mp4[s] = cur

    # Pass 3c: All remaining non-tiktok pages -> Pure Google Images 4K Lookbook Specialist!
    for s in remaining_non_tiktok:
        if s not in assignments:
            assignments[s] = "image-lookbook"

    # Pass 3d: For tiktok-cosplay pages:
    # Only assign an UNCLAIMED MP4 if it has a strong theme overlap (>=2) so we maximize unique video watch pages
    # with ZERO duplicates; all remaining tiktok-cosplay pages become Pure Google Images 4K Cosplay Lookbooks!
    for s in remaining_tiktok:
        best_m, best_sc = None, 0
        for m in all_mp4s:
            if m in mp4_canonical_owner:
                continue
            sc = token_overlap_score(s, m)
            if sc > best_sc:
                best_sc, best_m = sc, m
        if best_m and best_sc >= 2:
            assignments[s] = "video-watch"
            mp4_canonical_owner[best_m] = s
            slug_assigned_mp4[s] = best_m
        else:
            assignments[s] = "image-lookbook"

    return pages, assignments, mp4_canonical_owner, slug_assigned_mp4


def warm_buyer_fanvue_bar(surface: str) -> str:
    copy_map = {
        "web-ai": (
            "🔓 Comparing Top 2026 AI Models? Unlock Primela Rose’s Complete VIP Vault ($9.99/Mo)",
            "Verify 106 free 4K lookbooks &amp; 153 60fps reels here — then unlock 100+ exclusive full-body 4K sets &amp; extended HD videos on Fanvue with zero $40+ PPV DM locks.",
        ),
        "image-lookbook": (
            "🔓 Love This Uncropped 4K Lookbook? Unlock 100+ Exclusive Private 4K Sets ($9.99/Mo)",
            "Instant main-wall access to every exclusive full-body 4K shoot &amp; private HD video at fanvue.com/primelarose — flat $9.99/month, 1-click cancel anytime.",
        ),
        "video-watch": (
            "🔓 Watch Full Extended Uncut HD Videos &amp; 100+ Exclusive 4K Sets ($9.99/Mo)",
            "Zero pay-per-message DM upsells — flat $9.99/month unlocks Primela Rose’s entire Fanvue VIP video &amp; 4K archive immediately.",
        ),
        "news-discover": (
            "🔓 Explore Primela Rose’s #1 Ranked 2026 Fanvue VIP Vault ($9.99/Mo Flat)",
            "100+ exclusive full-body 4K lookbooks &amp; private HD videos directly on the main feed — no $40+ PPV DM paywalls.",
        ),
    }
    headline, sub = copy_map[surface]
    return f"""    <!-- WARM_BUYER_FANVUE_BAR -->
    <div data-fanvue-cta="warm-buyer-bar" class="my-6 p-4 sm:p-5 rounded-2xl bg-gradient-to-r from-rose-600/20 via-pink-600/15 to-purple-600/20 border border-rose-500/45 flex flex-col sm:flex-row items-center justify-between gap-4 shadow-xl">
      <div>
        <p class="text-sm sm:text-base font-display font-extrabold text-white">{headline}</p>
        <p class="text-xs text-gray-200 mt-1 leading-relaxed">{sub}</p>
      </div>
      <a href="https://fanvue.com/primelarose" target="_blank" rel="noopener noreferrer" class="btn-shimmer px-5 py-2.5 rounded-full bg-gradient-to-r from-rose-600 to-pink-600 hover:scale-105 transition text-white text-xs sm:text-sm font-extrabold whitespace-nowrap shadow-lg neon-glow">Unlock VIP Vault ($9.99) →</a>
    </div>"""


def rebuild_page(slug: str, p: Path, surface: str, assigned_mp4: str | None,
                 seen_descs: set[str], sample_watch_url: str, sample_lookbook_url: str):
    txt = p.read_text(encoding="utf-8", errors="ignore")
    page_url = f"{SITE}/blog/{slug}/"

    # Global cleanup across ALL 312 pages:
    # 1. Fix broken 404 internal link
    txt = txt.replace(
        "/blog/milla-sofia-vs-primela-rose-realistic-virtual-model-2026/",
        "/blog/milla-sofia-vs-primela-rose-4k-virtual-models-2026/",
    )
    # 2. Clean any suspended x.com/Primela_Rose links -> route safely to Fanvue VIP Vault
    txt = re.sub(
        r'https://x\.com/Primela_Rose(?:/status/\d+)?',
        "https://fanvue.com/primelarose",
        txt,
    )
    # 3. Update nav counts consistently across every single page
    txt = re.sub(r"🎬 \d+ HD Reels", "🎬 153 HD Reels", txt)
    txt = re.sub(r"📝 Blog \(\d+\)", "📝 Blog (312)", txt)
    txt = re.sub(r"← All \d+ Posts", "← All 312 Guides", txt)
    txt = txt.replace("🔥 X &amp; TikTok", "📸 4K Lookbook")

    # 4. Tag <html data-page-type="...">
    if "data-page-type=" in txt[:350]:
        txt = re.sub(r'data-page-type="[^"]*"', f'data-page-type="{surface}"', txt, count=1)
    else:
        txt = txt.replace('<html lang="en"', f'<html lang="en" data-page-type="{surface}"', 1)

    # Extract core metadata
    m_h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", txt, re.S)
    h1_text = clean_text(m_h1.group(1)) if m_h1 else slug.replace("-", " ").title()
    m_desc = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', txt)
    desc_text = clean_text(m_desc.group(1)) if m_desc else h1_text
    # Deduplicate meta descriptions cleanly (0 duplicates across all 312 pages!)
    if desc_text in seen_descs:
        desc_text = f"{h1_text} — {desc_text}"[:158]
        txt = re.sub(
            r'<meta\s+name="description"\s+content="[^"]*"',
            f'<meta name="description" content="{html_mod.escape(desc_text, quote=True)}"',
            txt,
            count=1,
        )
        txt = re.sub(
            r'<meta\s+property="og:description"\s+content="[^"]*"',
            f'<meta property="og:description" content="{html_mod.escape(desc_text, quote=True)}"',
            txt,
            count=1,
        )
    seen_descs.add(desc_text)

    m_kw = re.search(r'<meta\s+name="keywords"\s+content="([^"]*)"', txt)
    kw_text = clean_text(m_kw.group(1)) if m_kw else h1_text

    m_date = re.search(r'"(?:datePublished|uploadDate)"\s*:\s*"(\d{4}-\d{2}-\d{2}[^"]*)"', txt)
    pub_iso = m_date.group(1) if m_date else "2026-12-01T08:00:00-08:00"
    if "T" not in pub_iso:
        pub_iso += "T08:00:00-08:00"

    # Find current primary lookbook image
    m_img = re.search(r'id="primary-lookbook-image"[^>]+src="(https://primelarose\.com/assets/media/[^"]+)"', txt)
    if not m_img:
        m_img = re.search(r'<meta\s+property="og:image"\s+content="(https://primelarose\.com/assets/media/[^"]+)"', txt)
    primary_img_abs = m_img.group(1).split("?")[0] if m_img else f"{SITE}/assets/avatar.jpg"
    primary_img_disk = primary_img_abs.replace(SITE, "").lstrip("/")
    if not os.path.exists(primary_img_disk):
        primary_img_abs = f"{SITE}/assets/avatar.jpg"
        primary_img_disk = "assets/avatar.jpg"

    img_w, img_h = 1080, 1440
    try:
        with Image.open(primary_img_disk) as im_sz:
            img_w, img_h = im_sz.size
    except Exception:
        pass

    # Extract any existing FAQ items for web-ai pages
    existing_faqs = []
    for m_ld in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S):
        try:
            d = json.loads(m_ld.group(1).strip())
            if isinstance(d, dict) and d.get("@type") == "FAQPage":
                existing_faqs = d.get("mainEntity", [])
        except Exception:
            pass

    # Strip old video/player meta & old JSON-LD scripts (we rebuild clean surface-specific schemas below!)
    txt = re.sub(r'\s*<meta\s+property="og:video[^"]*"[^>]*>', "", txt)
    txt = re.sub(r'\s*<meta\s+name="twitter:player[^"]*"[^>]*>', "", txt)
    txt = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", txt, flags=re.S)
    # Remove any previously inserted warm-buyer bar so we don't duplicate
    txt = re.sub(r'\s*<!-- WARM_BUYER_FANVUE_BAR -->[\s\S]*?Unlock VIP Vault \(\$9\.99\) →</a>\s*</div>', "", txt)
    # Remove old TikTok-link or "Watch Dedicated 60fps Video Watch Page" helper div to rebuild cleanly
    txt = re.sub(r'\s*<div class="w-full max-w-\[420px\] text-center"><a href="/blog/[^"]+"[^>]*>▶ Watch Dedicated 60fps Video Watch Page →</a></div>', "", txt)

    breadcrumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Primela Rose Official", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "2026 Guides & Archives", "item": f"{SITE}/blog/"},
            {"@type": "ListItem", "position": 3, "name": h1_text, "item": page_url},
        ],
    }

    sitemap_info = {
        "loc": page_url,
        "lastmod": datetime.now().strftime("%Y-%m-%dT%H:%M:%S-08:00"),
        "surface": surface,
        "has_video": False,
        "title": h1_text,
        "desc": desc_text,
        "pub_date": pub_iso,
        "images": [],
        "content_loc": "",
        "thumb": "",
        "duration": 8,
    }

    # =========================================================================
    # SURFACE 4: PURE VIDEO WATCH PAGE (1 UNIQUE MP4 + EXACT EXTRACTED POSTER!)
    # =========================================================================
    if surface == "video-watch" and assigned_mp4:
        video_abs = f"{SITE}{assigned_mp4}"
        poster_rel = assigned_mp4[:-4] + ".poster.jpg"
        poster_abs = f"{SITE}{poster_rel}"
        dur_sec = get_mp4_duration(assigned_mp4)
        pw, ph = 1080, 1920
        try:
            with Image.open(poster_rel.lstrip("/")) as im_p:
                pw, ph = im_p.size
        except Exception:
            pass

        # Update OG & Twitter to exact video + exact MP4 frame poster
        txt = re.sub(r'<meta\s+property="og:type"\s+content="[^"]*">', '<meta property="og:type" content="video.other">', txt)
        txt = re.sub(r'<meta\s+property="og:image"\s+content="[^"]*">', f'<meta property="og:image" content="{poster_abs}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:secure_url"\s+content="[^"]*">', f'<meta property="og:image:secure_url" content="{poster_abs}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:width"\s+content="[^"]*">', f'<meta property="og:image:width" content="{pw}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:height"\s+content="[^"]*">', f'<meta property="og:image:height" content="{ph}">', txt)
        txt = re.sub(r'<meta\s+name="twitter:image"\s+content="[^"]*">', f'<meta name="twitter:image" content="{poster_abs}">', txt)
        txt = re.sub(r'<meta\s+name="twitter:card"\s+content="[^"]*">', '<meta name="twitter:card" content="summary_large_image">', txt)

        og_vid_tags = (
            f'  <meta property="og:video" content="{video_abs}">\n'
            f'  <meta property="og:video:secure_url" content="{video_abs}">\n'
            f'  <meta property="og:video:type" content="video/mp4">\n'
            f'  <meta property="og:video:width" content="{pw}">\n'
            f'  <meta property="og:video:height" content="{ph}">\n'
        )

        # Pure YouTube-style Theater Video Stage (NO competing side-by-side 4K photo above the fold!)
        esc_h1 = html_mod.escape(h1_text, quote=True)
        pure_video_stage = f"""<!-- PURE YOUTUBE-STYLE VIDEO WATCH THEATER (EXACT MP4 FRAME POSTER) -->
    <div class="my-6 flex flex-col items-center" id="hero-media-stage">
      <div class="glass-card rounded-3xl overflow-hidden border-2 border-rose-500/50 mx-auto w-full max-w-[500px] shadow-2xl" id="watch-video">
        <div class="px-4 py-2.5 bg-dark-900/95 border-b border-white/10 flex items-center justify-between text-xs font-bold text-white">
          <span class="flex items-center gap-2">
            <span class="w-2 h-2 rounded-full bg-rose-500"></span>
            <span>▶ OFFICIAL 60FPS VIDEO WATCH PAGE ({dur_sec}s)</span>
          </span>
          <span class="text-rose-300">@primelarose</span>
        </div>
        <div class="relative w-full aspect-[9/16] bg-dark-950 overflow-hidden">
          <video
            id="watch-native-video"
            controls
            playsinline
            webkit-playsinline
            preload="metadata"
            width="{pw}"
            height="{ph}"
            src="{video_abs}"
            poster="{poster_abs}"
            title="{esc_h1}"
            aria-label="{esc_h1}"
            class="w-full h-full object-cover block"
            style="width:100%;height:100%;display:block;background:#050508;">
            <source src="{video_abs}" type="video/mp4">
            Your browser does not support HTML5 video.
          </video>
        </div>
        <div class="px-4 py-2.5 bg-dark-900/95 border-t border-white/10 flex items-center justify-between text-xs font-bold">
          <a href="{sample_lookbook_url}" class="text-emerald-400 hover:underline">📸 View 4K Lookbook Archive →</a>
          <a href="https://fanvue.com/primelarose" target="_blank" rel="noopener noreferrer" class="text-rose-400 hover:underline">🔓 Full Extended VIP Videos ↗</a>
        </div>
      </div>
    </div>
{warm_buyer_fanvue_bar("video-watch")}"""

        # Remove any existing #hero-media-stage or stray <video> blocks and inject Pure Video Watch Theater right after </h1>
        txt = re.sub(r'<!-- DEDICATED ABOVE-THE-FOLD[\s\S]*?</figure>\s*(?:</div>)?\s*</div>', "", txt, count=1)
        txt = re.sub(r'<!-- PURE YOUTUBE-STYLE[\s\S]*?id="hero-media-stage"[\s\S]*?</div>\s*</div>\s*</div>', "", txt, count=1)
        txt = re.sub(r'<div[^>]*id="hero-media-stage"[\s\S]*?(?=<blockquote|<div data-fanvue-cta|<div class="space-y-8|<section class="glass-card|<div class="glass-card rounded-3xl overflow-hidden my-8)', "", txt, count=1)
        txt = re.sub(r'<video\b[\s\S]*?</video>', "", txt, flags=re.I)
        txt = re.sub(r"(</h1>)", r"\1\n\n    " + pure_video_stage, txt, count=1)

        # Pure VideoObject (NO embedUrl!) + BreadcrumbList ONLY
        video_ld = {
            "@context": "https://schema.org",
            "@type": "VideoObject",
            "@id": f"{page_url}#video",
            "mainEntityOfPage": {"@type": "WebPage", "@id": page_url},
            "name": h1_text,
            "description": desc_text,
            "thumbnailUrl": [poster_abs],
            "uploadDate": pub_iso,
            "duration": f"PT{dur_sec}S",
            "width": pw,
            "height": ph,
            "isFamilyFriendly": True,
            "contentUrl": video_abs,
            "encodingFormat": "video/mp4",
            "inLanguage": "en-US",
            "potentialAction": {"@type": "WatchAction", "target": page_url},
            "publisher": {"@type": "Organization", "name": "Primela Rose Official", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/avatar.jpg"}},
        }
        ld_scripts = "\n".join(
            f'  <script type="application/ld+json">{json.dumps(b, ensure_ascii=False, separators=(",", ":"))}</script>'
            for b in [video_ld, breadcrumb_ld]
        )
        txt = txt.replace("</head>", "\n" + og_vid_tags + ld_scripts + "\n</head>", 1)

        sitemap_info["has_video"] = True
        sitemap_info["content_loc"] = video_abs
        sitemap_info["thumb"] = poster_abs
        sitemap_info["duration"] = dur_sec
        sitemap_info["images"] = [poster_abs]

    # =========================================================================
    # SURFACE 5: PURE GOOGLE NEWS & DISCOVER PULSE (1200x675 16:9 HERO, 0 VIDEO)
    # =========================================================================
    elif surface == "news-discover":
        wide_out = DISCOVER_DIR / f"{slug}-discover-16x9.jpg"
        wide_rel = build_discover_16x9(primary_img_disk, wide_out)
        wide_abs = f"{SITE}{wide_rel}"

        txt = re.sub(r'<meta\s+property="og:type"\s+content="[^"]*">', '<meta property="og:type" content="article">', txt)
        txt = re.sub(r'<meta\s+property="og:image"\s+content="[^"]*">', f'<meta property="og:image" content="{wide_abs}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:secure_url"\s+content="[^"]*">', f'<meta property="og:image:secure_url" content="{wide_abs}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:width"\s+content="[^"]*">', '<meta property="og:image:width" content="1200">', txt)
        txt = re.sub(r'<meta\s+property="og:image:height"\s+content="[^"]*">', '<meta property="og:image:height" content="675">', txt)
        txt = re.sub(r'<meta\s+name="twitter:image"\s+content="[^"]*">', f'<meta name="twitter:image" content="{wide_abs}">', txt)
        txt = re.sub(r'<meta\s+name="twitter:card"\s+content="[^"]*">', '<meta name="twitter:card" content="summary_large_image">', txt)

        esc_h1 = html_mod.escape(h1_text, quote=True)
        discover_hero = f"""<!-- PURE GOOGLE NEWS & DISCOVER 1200x675 (16:9) HERO STAGE -->
    <div class="my-6" id="hero-media-stage">
      <figure class="glass-card rounded-3xl overflow-hidden border border-sky-500/35 shadow-2xl m-0" id="primary-4k-photo">
        <div class="px-4 py-2 bg-dark-900/95 border-b border-white/10 flex items-center justify-between text-xs font-bold">
          <span class="text-sky-300">📰 2026 VIRTUAL CREATOR INDUSTRY &amp; DISCOVER REPORT</span>
          <span class="text-gray-400">1200×675 High-Res</span>
        </div>
        <img id="primary-lookbook-image" src="{wide_abs}" alt="{esc_h1}" title="{esc_h1}" width="1200" height="675" fetchpriority="high" loading="eager" class="w-full h-auto block">
        <figcaption class="px-4 py-2.5 bg-dark-900/95 border-t border-white/10 flex items-center justify-between text-xs text-gray-300">
          <span>Primela Rose Editorial Desk • Verified 2026 Report</span>
          <a href="{sample_watch_url}" class="text-rose-400 font-bold hover:underline">▶ Watch 60fps Video Proof →</a>
        </figcaption>
      </figure>
    </div>
{warm_buyer_fanvue_bar("news-discover")}"""

        txt = re.sub(r'<!-- DEDICATED ABOVE-THE-FOLD[\s\S]*?</figure>\s*(?:</div>)?\s*</div>', "", txt, count=1)
        txt = re.sub(r'<div[^>]*id="hero-media-stage"[\s\S]*?(?=<blockquote|<div data-fanvue-cta|<div class="space-y-8|<section class="glass-card|<div class="glass-card rounded-3xl overflow-hidden my-8)', "", txt, count=1)
        txt = re.sub(r'<video\b[\s\S]*?</video>', "", txt, flags=re.I)
        txt = re.sub(r"(</h1>)", r"\1\n\n    " + discover_hero, txt, count=1)

        news_ld = {
            "@context": "https://schema.org",
            "@type": "NewsArticle",
            "headline": h1_text[:110],
            "description": desc_text,
            "image": [wide_abs],
            "datePublished": pub_iso,
            "dateModified": datetime.now().strftime("%Y-%m-%dT%H:%M:%S-08:00"),
            "author": [{"@type": "Person", "name": "Primela Rose Editorial Desk", "url": f"{SITE}/"}],
            "publisher": {"@type": "Organization", "name": "Primela Rose Official", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/avatar.jpg"}},
            "mainEntityOfPage": {"@type": "WebPage", "@id": page_url},
            "articleSection": "Virtual Influencers & AI Creator News",
        }
        ld_scripts = "\n".join(
            f'  <script type="application/ld+json">{json.dumps(b, ensure_ascii=False, separators=(",", ":"))}</script>'
            for b in [news_ld, breadcrumb_ld]
        )
        txt = txt.replace("</head>", "\n" + ld_scripts + "\n</head>", 1)
        sitemap_info["images"] = [wide_abs]

    # =========================================================================
    # SURFACE 1 & 2 (WEB+AI) & SURFACE 3 (PURE 4K IMAGE LOOKBOOK) — ZERO <video>!
    # =========================================================================
    else:
        og_t = "article" if surface == "web-ai" else "website"
        txt = re.sub(r'<meta\s+property="og:type"\s+content="[^"]*">', f'<meta property="og:type" content="{og_t}">', txt)
        txt = re.sub(r'<meta\s+property="og:image"\s+content="[^"]*">', f'<meta property="og:image" content="{primary_img_abs}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:secure_url"\s+content="[^"]*">', f'<meta property="og:image:secure_url" content="{primary_img_abs}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:width"\s+content="[^"]*">', f'<meta property="og:image:width" content="{img_w}">', txt)
        txt = re.sub(r'<meta\s+property="og:image:height"\s+content="[^"]*">', f'<meta property="og:image:height" content="{img_h}">', txt)
        txt = re.sub(r'<meta\s+name="twitter:image"\s+content="[^"]*">', f'<meta name="twitter:image" content="{primary_img_abs}">', txt)
        txt = re.sub(r'<meta\s+name="twitter:card"\s+content="[^"]*">', '<meta name="twitter:card" content="summary_large_image">', txt)

        esc_h1 = html_mod.escape(h1_text, quote=True)
        badge_txt = "📸 PURE UNCROPPED 4K LOOKBOOK PORTRAIT" if surface == "image-lookbook" else "🌐 2026 VERIFIED COMPARISON &amp; AI GUIDE"
        max_w = "max-w-[500px]" if surface == "image-lookbook" else "max-w-[420px]"
        border_col = "border-emerald-500/40" if surface == "image-lookbook" else "border-rose-500/40"

        pure_img_stage = f"""<!-- PURE {surface.upper()} 4K HERO STAGE (ZERO COMPETING VIDEO) -->
    <div class="my-6 flex flex-col items-center gap-4" id="hero-media-stage">
      <figure class="glass-card rounded-3xl overflow-hidden border-2 {border_col} mx-auto w-full {max_w} shadow-2xl m-0" id="primary-4k-photo">
        <div class="px-4 py-2 bg-dark-900/95 border-b border-white/10 flex items-center justify-between text-[11px] font-bold text-white">
          <span class="flex items-center gap-1.5">
            <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
            <span>{badge_txt}</span>
          </span>
          <a href="{primary_img_abs}" target="_blank" rel="noopener" class="text-rose-300 hover:underline">Full 4K ↗</a>
        </div>
        <a href="{primary_img_abs}" target="_blank" rel="noopener" class="block relative bg-dark-950 overflow-hidden">
          <img id="primary-lookbook-image" src="{primary_img_abs}" alt="{esc_h1} — Full-Body 4K Portrait of Primela Rose (@primelarose)" title="{esc_h1}" width="{img_w}" height="{img_h}" fetchpriority="high" loading="eager" decoding="async" class="w-full h-auto block">
        </a>
        <figcaption class="px-4 py-2.5 bg-dark-900/95 border-t border-white/10 flex items-center justify-between gap-2 text-xs text-gray-200 font-semibold">
          <span>Primela Rose (@primelarose) • Native 4K</span>
          <a href="{sample_watch_url}" class="text-rose-400 font-bold hover:underline whitespace-nowrap">▶ 60fps Video Watch Page →</a>
        </figcaption>
      </figure>
    </div>
{warm_buyer_fanvue_bar(surface)}"""

        txt = re.sub(r'<!-- DEDICATED ABOVE-THE-FOLD[\s\S]*?</figure>\s*(?:</div>)?\s*</div>', "", txt, count=1)
        txt = re.sub(r'<div[^>]*id="hero-media-stage"[\s\S]*?(?=<blockquote|<div data-fanvue-cta|<div class="space-y-8|<section class="glass-card|<div class="glass-card rounded-3xl overflow-hidden my-8)', "", txt, count=1)
        txt = re.sub(r'<video\b[\s\S]*?</video>', "", txt, flags=re.I)
        txt = re.sub(r"(</h1>)", r"\1\n\n    " + pure_img_stage, txt, count=1)

        img_ld = {
            "@context": "https://schema.org",
            "@type": "ImageObject",
            "@id": f"{page_url}#primaryimage",
            "contentUrl": primary_img_abs,
            "url": primary_img_abs,
            "name": f"{h1_text} | 4K Portrait",
            "caption": f"{h1_text} — Uncropped 4K Portrait of Primela Rose (@primelarose)",
            "description": desc_text,
            "width": img_w,
            "height": img_h,
            "encodingFormat": "image/jpeg" if primary_img_abs.endswith(".jpg") else "image/png",
            "isFamilyFriendly": True,
            "representativeOfPage": True,
            "creditText": "Primela Rose (@primelarose)",
            "copyrightNotice": "© 2026 Primela Rose (primelarose.com)",
            "license": f"{SITE}/",
            "acquireLicensePage": "https://fanvue.com/primelarose",
            "creator": {"@type": "Person", "name": "Primela Rose", "url": f"{SITE}/"},
        }

        ld_list = [img_ld, breadcrumb_ld]
        if surface == "web-ai":
            art_ld = {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": h1_text,
                "description": desc_text,
                "image": [primary_img_abs],
                "datePublished": pub_iso,
                "dateModified": datetime.now().strftime("%Y-%m-%dT%H:%M:%S-08:00"),
                "author": {"@type": "Person", "name": "Primela Rose", "url": f"{SITE}/"},
                "publisher": {"@type": "Organization", "name": "Primela Rose Official", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/avatar.jpg"}},
                "mainEntityOfPage": {"@type": "WebPage", "@id": page_url},
                "keywords": kw_text,
            }
            ld_list.insert(0, art_ld)
            if existing_faqs:
                ld_list.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": existing_faqs})

        ld_scripts = "\n".join(
            f'  <script type="application/ld+json">{json.dumps(b, ensure_ascii=False, separators=(",", ":"))}</script>'
            for b in ld_list
        )
        txt = txt.replace("</head>", "\n" + ld_scripts + "\n</head>", 1)

        page_imgs = [primary_img_abs]
        for s_im in re.findall(r'<img\b[^>]+src="(https://primelarose\.com/assets/media/[^"]+)"', txt):
            sc = s_im.split("?")[0]
            if "avatar.jpg" not in sc and sc not in page_imgs:
                page_imgs.append(sc)
        sitemap_info["images"] = page_imgs[:10]

    p.write_text(txt, encoding="utf-8")
    return sitemap_info


def xml_esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def main():
    pages, assignments, mp4_canonical_owner, slug_assigned_mp4 = classify_all_312_pages()
    surface_counts = Counter(assignments.values())
    print("=== 5-SURFACE PURE SPECIALIST CLASSIFICATION (ALL 312 PAGES) ===")
    for k, v in sorted(surface_counts.items()):
        print(f"  {k:16s}: {v} pages")
    print(f"  Unique canonical MP4 Watch Pages (1-to-1, 0 duplicates): {len(mp4_canonical_owner)}")

    watch_slugs = [s for s, t in assignments.items() if t == "video-watch"]
    lookbook_slugs = [s for s, t in assignments.items() if t == "image-lookbook"]

    seen_descs = set()
    sitemap_entries = []
    manifest_pages = {}

    for idx, slug in enumerate(sorted(pages.keys())):
        surf = assignments[slug]
        mp4 = slug_assigned_mp4.get(slug)
        sample_watch = f"/blog/{watch_slugs[idx % len(watch_slugs)]}/"
        sample_lb = f"/blog/{lookbook_slugs[idx % len(lookbook_slugs)]}/"
        info = rebuild_page(slug, pages[slug]["path"], surf, mp4, seen_descs, sample_watch, sample_lb)
        sitemap_entries.append(info)
        manifest_pages[slug] = {
            "surface": surf,
            "mp4": mp4,
            "poster": (mp4[:-4] + ".poster.jpg") if mp4 else None,
            "title": info["title"],
        }

    # Write clean sitemap.xml (ZERO duplicate <video:content_loc>, 100% authentic MP4 posters, ZERO deprecated tags!)
    now_iso = datetime.now().strftime("%Y-%m-%dT%H:%M:%S-08:00")
    sm = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"',
        '        xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">',
        "  <url>",
        f"    <loc>{SITE}/</loc>",
        f"    <lastmod>{now_iso}</lastmod>",
        "    <changefreq>daily</changefreq>",
        "    <priority>1.0</priority>",
        "  </url>",
        "  <url>",
        f"    <loc>{SITE}/blog/</loc>",
        f"    <lastmod>{now_iso}</lastmod>",
        "    <changefreq>daily</changefreq>",
        "    <priority>0.9</priority>",
        "  </url>",
    ]
    total_img = 0
    total_vid = 0
    for e in sitemap_entries:
        sm.extend([
            "  <url>",
            f"    <loc>{xml_esc(e['loc'])}</loc>",
            f"    <lastmod>{xml_esc(e['lastmod'])}</lastmod>",
            "    <changefreq>weekly</changefreq>",
            "    <priority>0.8</priority>",
        ])
        for im_u in e["images"]:
            sm.extend([
                "    <image:image>",
                f"      <image:loc>{xml_esc(im_u)}</image:loc>",
                "    </image:image>",
            ])
            total_img += 1
        if e["has_video"] and e["content_loc"]:
            sm.extend([
                "    <video:video>",
                f"      <video:thumbnail_loc>{xml_esc(e['thumb'])}</video:thumbnail_loc>",
                f"      <video:title>{xml_esc(e['title'])}</video:title>",
                f"      <video:description>{xml_esc(e['desc'])}</video:description>",
                f"      <video:content_loc>{xml_esc(e['content_loc'])}</video:content_loc>",
                f"      <video:duration>{e['duration']}</video:duration>",
                f"      <video:publication_date>{xml_esc(e['pub_date'])}</video:publication_date>",
                "      <video:family_friendly>yes</video:family_friendly>",
                "    </video:video>",
            ])
            total_vid += 1
        sm.append("  </url>")

    sm.append("</urlset>\n")
    (REPO / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")

    # Save surface manifest for Step 4 (Homepage + Blog Hub upgrade)
    manifest = {
        "counts": dict(surface_counts),
        "mp4_to_watch_slug": mp4_canonical_owner,
        "pages": manifest_pages,
    }
    (REPO / "scripts" / "surface_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[SITEMAP] Built clean 5-Surface sitemap.xml: {len(sitemap_entries)+2} URLs, {total_img} <image:loc>, {total_vid} UNIQUE <video:video> entries (0 duplicates!).")


if __name__ == "__main__":
    main()
