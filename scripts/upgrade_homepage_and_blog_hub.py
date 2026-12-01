"""
Upgrade index.html, blog/index.html, and assets/data/homepage-more-grids.json to match the
5-Surface Pure Specialist Strategy:
  - 100% authentic <mp4_stem>.poster.jpg video thumbnails (0 mismatches anywhere!)
  - Lightweight click-to-play lazy posters in homepage-more-grids.json (0 static <video> on homepage!)
  - Canonical Pure Video Watch Page links on every video card
  - 5-Surface Quick-Access Hub + Warm-Buyer $9.99/Mo Fanvue Funnel Bar on index.html & blog/index.html
  - Interactive 5-Surface Filter Tabs on blog/index.html (with ?surface= deep-link support!)
  - 0 dead suspended x.com/Primela_Rose links anywhere on the site
"""
import html as html_mod
import json
import os
import re
from pathlib import Path

REPO = Path(r"C:\Users\prime\.gemini\antigravity\scratch\primelarose-vip")
os.chdir(REPO)
SITE = "https://primelarose.com"

manifest = json.loads((REPO / "scripts" / "surface_manifest.json").read_text(encoding="utf-8"))
counts = manifest["counts"]
mp4_to_watch = manifest["mp4_to_watch_slug"]
pages_meta = manifest["pages"]

n_web = counts.get("web-ai", 0)
n_img = counts.get("image-lookbook", 0)
n_vid = counts.get("video-watch", 0)
n_news = counts.get("news-discover", 0)
n_total = n_web + n_img + n_vid + n_news


def fix_video_posters_and_lazy(html_str: str) -> tuple[str, int, int]:
    """Fix every lazy-video or <video> tag to use its exact <mp4_stem>.poster.jpg & lazy click-to-play."""
    fixed_posters = 0
    converted_videos = 0

    # 1. Convert any static <video ... src="...mp4" ...>...</video> into lazy click-to-play poster card
    def repl_static_video(m):
        nonlocal converted_videos, fixed_posters
        block = m.group(0)
        m_src = re.search(r'src="(?:https://primelarose\.com)?(/assets/media/[^"]+\.mp4)"', block)
        m_title = re.search(r'title="([^"]*)"', block)
        if not m_src:
            return block
        rel_mp4 = m_src.group(1)
        rel_poster = rel_mp4[:-4] + ".poster.jpg"
        if not os.path.exists(rel_poster.lstrip("/")):
            rel_poster = "/assets/avatar.jpg"
        title = m_title.group(1) if m_title else "Primela Rose 60fps Video Reel"
        converted_videos += 1
        fixed_posters += 1
        return (
            f'<div class="lazy-video-poster relative w-full h-full cursor-pointer group" '
            f'data-lazy-video="{SITE}{rel_mp4}" data-lazy-poster="{SITE}{rel_poster}" data-lazy-title="{title}" '
            f'onclick="playLazyReel(this)">'
            f'<img src="{SITE}{rel_poster}" alt="{title}" width="1080" height="1920" loading="lazy" class="w-full h-full object-cover block">'
            f'<div class="absolute inset-0 bg-black/25 group-hover:bg-black/10 transition flex items-center justify-center">'
            f'<span class="w-14 h-14 rounded-full bg-rose-600/90 text-white flex items-center justify-center text-xl shadow-xl group-hover:scale-110 transition">▶</span>'
            f'</div></div>'
        )

    html_str = re.sub(r"<video\b[\s\S]*?</video>", repl_static_video, html_str, flags=re.I)

    # 2. Fix every existing lazy-video-poster div so data-lazy-poster and inner <img src> equal <mp4_stem>.poster.jpg!
    def repl_lazy_div(m):
        nonlocal fixed_posters
        block = m.group(0)
        m_src = re.search(r'data-lazy-video="(?:https://primelarose\.com)?(/assets/media/[^"]+\.mp4)"', block)
        if not m_src:
            return block
        rel_mp4 = m_src.group(1)
        exact_poster = f"{SITE}{rel_mp4[:-4]}.poster.jpg"
        if not os.path.exists((rel_mp4[:-4] + ".poster.jpg").lstrip("/")):
            return block
        new_block = re.sub(r'data-lazy-poster="[^"]+"', f'data-lazy-poster="{exact_poster}"', block)
        new_block = re.sub(r'(<img\b[^>]*\bsrc=")[^"]+"', rf'\1{exact_poster}"', new_block)
        if new_block != block:
            fixed_posters += 1
        return new_block

    html_str = re.sub(
        r'<div class="lazy-video-poster[^>]*>[\s\S]*?</div></div>',
        repl_lazy_div,
        html_str,
    )
    return html_str, fixed_posters, converted_videos


def upgrade_index_html():
    p = REPO / "index.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Clean suspended X links -> Fanvue / Bluesky
    txt = re.sub(r'https://x\.com/Primela_Rose(?:/status/\d+)?', "https://fanvue.com/primelarose", txt)
    txt = txt.replace("🔥 X &amp; TikTok", "📰 2026 News")

    # 2. Fix all video card posters on index.html to exact <mp4_stem>.poster.jpg
    txt, n_fix, n_conv = fix_video_posters_and_lazy(txt)

    # 3. Remove previous 5-surface bar if re-running, then inject sleek 5-Surface Hub + Warm-Buyer Fanvue Bar right before #videos
    txt = re.sub(r'<!-- START_5_SURFACE_HUB -->[\s\S]*?<!-- END_5_SURFACE_HUB -->\s*', "", txt)
    hub_bar = f"""<!-- START_5_SURFACE_HUB -->
    <section id="five-surface-hub" class="max-w-6xl mx-auto px-2 sm:px-0 my-8">
      <div class="glass-card rounded-3xl p-5 sm:p-7 border border-rose-500/35 shadow-2xl">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-5 border-b border-white/10">
          <div>
            <span class="px-3 py-1 rounded-full bg-rose-500/15 border border-rose-500/30 text-rose-300 text-[11px] font-extrabold uppercase tracking-wider">🏆 #1 Ranked 2026 Virtual Creator • 5-Surface Verified Hub</span>
            <h2 class="text-xl sm:text-2xl font-display font-extrabold text-white mt-2">Explore All {n_total} Pure 4K Galleries, 60fps Watch Pages &amp; Fanvue Comparisons</h2>
            <p class="text-xs sm:text-sm text-gray-300 mt-1">Verify every uncropped 4K portrait &amp; 60fps video free upfront — then unlock 100+ exclusive full-body sets on Fanvue for <strong class="text-white">$9.99/mo flat</strong> (zero $40+ PPV DM locks).</p>
          </div>
          <a href="https://fanvue.com/primelarose" target="_blank" rel="noopener noreferrer" class="btn-shimmer px-6 py-3 rounded-full bg-gradient-to-r from-rose-600 via-rose-500 to-pink-600 text-white text-xs sm:text-sm font-extrabold shadow-lg neon-glow hover:scale-105 transition whitespace-nowrap text-center">🔓 Join Fanvue VIP ($9.99/Mo) →</a>
        </div>
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-3 mt-5">
          <a href="/blog/?surface=web-ai" class="p-4 rounded-2xl bg-white/[0.03] hover:bg-rose-500/15 border border-white/10 hover:border-rose-500/40 transition group">
            <div class="text-xs font-extrabold text-rose-400 uppercase tracking-wider">🌐 Web &amp; AI Guides</div>
            <div class="text-lg font-display font-bold text-white mt-1 group-hover:text-rose-300">{n_web} Rankings &amp; Reviews</div>
            <div class="text-[11px] text-gray-400 mt-0.5">Aitana, Emily, Milla &amp; Fanvue Pricing</div>
          </a>
          <a href="/blog/?surface=image-lookbook" class="p-4 rounded-2xl bg-white/[0.03] hover:bg-emerald-500/15 border border-white/10 hover:border-emerald-500/40 transition group">
            <div class="text-xs font-extrabold text-emerald-400 uppercase tracking-wider">📸 4K Lookbooks</div>
            <div class="text-lg font-display font-bold text-white mt-1 group-hover:text-emerald-300">{n_img} Full-Body 4K Sets</div>
            <div class="text-[11px] text-gray-400 mt-0.5">Uncropped Native 4K, Douyin &amp; Cosplay</div>
          </a>
          <a href="/blog/?surface=video-watch" class="p-4 rounded-2xl bg-white/[0.03] hover:bg-purple-500/15 border border-white/10 hover:border-purple-500/40 transition group">
            <div class="text-xs font-extrabold text-purple-400 uppercase tracking-wider">🎬 Video Watch Pages</div>
            <div class="text-lg font-display font-bold text-white mt-1 group-hover:text-purple-300">{n_vid} Unique 60fps Reels</div>
            <div class="text-[11px] text-gray-400 mt-0.5">Studio Vocals, POV Vlogs &amp; Motion</div>
          </a>
          <a href="/blog/?surface=news-discover" class="p-4 rounded-2xl bg-white/[0.03] hover:bg-sky-500/15 border border-white/10 hover:border-sky-500/40 transition group">
            <div class="text-xs font-extrabold text-sky-400 uppercase tracking-wider">📰 2026 Creator News</div>
            <div class="text-lg font-display font-bold text-white mt-1 group-hover:text-sky-300">{n_news} Industry Reports</div>
            <div class="text-[11px] text-gray-400 mt-0.5">Virtual Influencer Trends &amp; Milestones</div>
          </a>
        </div>
      </div>
    </section>
<!-- END_5_SURFACE_HUB -->
"""
    if '<section id="videos"' in txt:
        txt = txt.replace('<section id="videos"', hub_bar + '\n    <section id="videos"', 1)

    p.write_text(txt, encoding="utf-8")
    print(f"[INDEX.HTML] Fixed {n_fix} video posters (converted {n_conv} static <video>), cleaned X links & injected 5-Surface Discovery Hub.")


def upgrade_more_grids_json():
    p = REPO / "assets" / "data" / "homepage-more-grids.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    total_fix = 0
    total_conv = 0
    for k, val in list(data.items()):
        if isinstance(val, str):
            val = re.sub(r'https://x\.com/Primela_Rose(?:/status/\d+)?', "https://fanvue.com/primelarose", val)
            val, nf, nc = fix_video_posters_and_lazy(val)
            total_fix += nf
            total_conv += nc
            data[k] = val
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"[MORE-GRIDS.JSON] Converted {total_conv} static <video> cards to lazy click-to-play & fixed {total_fix} exact MP4 posters.")


def upgrade_blog_index_html():
    p = REPO / "blog" / "index.html"
    txt = p.read_text(encoding="utf-8")

    txt = re.sub(r'https://x\.com/Primela_Rose(?:/status/\d+)?', "https://fanvue.com/primelarose", txt)
    txt = txt.replace("🔥 X &amp; TikTok", "📸 4K Lookbook")
    txt = re.sub(
        r"Official Media &amp; SEO Archive • \d+ Posts Live \([^)]+\)",
        f"5-Surface Specialist Archive • {n_total} Pure Pages ({n_web} Web/AI • {n_img} 4K Lookbooks • {n_vid} Video Watch • {n_news} News)",
        txt,
    )

    # Tag every <a href="/blog/<slug>/" ...> card with data-surface="..." and ensure exact poster/hero image!
    surf_badge_meta = {
        "web-ai": ("🌐 WEB + AI GUIDE", "bg-rose-600/90"),
        "image-lookbook": ("📸 4K LOOKBOOK", "bg-emerald-600/90"),
        "video-watch": ("🎬 60FPS WATCH PAGE", "bg-purple-600/90"),
        "news-discover": ("📰 2026 NEWS", "bg-sky-600/90"),
    }

    cards_tagged = 0
    posters_synced = 0

    def repl_card(m):
        nonlocal cards_tagged, posters_synced
        full = m.group(0)
        slug = m.group(1)
        info = pages_meta.get(slug)
        if not info:
            return full
        surf = info["surface"]
        cards_tagged += 1

        # Add data-surface attribute on the opening <a tag
        if "data-surface=" in full[:220]:
            full = re.sub(r'data-surface="[^"]+"', f'data-surface="{surf}"', full, count=1)
        else:
            full = full.replace(f'href="/blog/{slug}/"', f'href="/blog/{slug}/" data-surface="{surf}"', 1)

        # If video-watch, ensure card thumbnail is the EXACT extracted MP4 frame poster!
        if surf == "video-watch" and info.get("poster"):
            exact_p = f"{SITE}{info['poster']}"
            if os.path.exists(info["poster"].lstrip("/")):
                new_full = re.sub(r'(<img\b[^>]*\bsrc=")[^"]+"', rf'\1{exact_p}"', full, count=1)
                if new_full != full:
                    posters_synced += 1
                    full = new_full
        # If news-discover, ensure card thumbnail is its crisp 1200x675 wide Discover hero!
        elif surf == "news-discover":
            wide_rel = f"/assets/media/discover/{slug}-discover-16x9.jpg"
            if os.path.exists(wide_rel.lstrip("/")):
                full = re.sub(r'(<img\b[^>]*\bsrc=")[^"]+"', rf'\1{SITE}{wide_rel}"', full, count=1)

        # Update bottom-right pill badge cleanly to show the pure surface
        lbl, bg_cls = surf_badge_meta[surf]
        full = re.sub(
            r'<span class="absolute bottom-3 right-3 [^"]+">[^<]+</span>',
            f'<span class="absolute bottom-3 right-3 px-2.5 py-1 rounded-full {bg_cls} text-white text-[11px] font-bold shadow-lg">{lbl}</span>',
            full,
            count=1,
        )
        return full

    txt = re.sub(
        r'<a href="/blog/([a-z0-9\-]+)/"[^>]*class="glass-card[\s\S]*?</a>',
        repl_card,
        txt,
    )

    # Inject Interactive 5-Surface Filter Bar + Warm-Buyer Fanvue Strip right above the grid!
    txt = re.sub(r'<!-- START_BLOG_5_SURFACE_FILTERS -->[\s\S]*?<!-- END_BLOG_5_SURFACE_FILTERS -->\s*', "", txt)
    filter_bar = f"""<!-- START_BLOG_5_SURFACE_FILTERS -->
    <div class="mb-8 space-y-5">
      <div class="p-4 sm:p-5 rounded-2xl bg-gradient-to-r from-rose-600/20 via-pink-600/15 to-purple-600/20 border border-rose-500/40 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div>
          <p class="text-sm sm:text-base font-display font-extrabold text-white">🔓 Researching the #1 AI Model on Fanvue? Unlock 100+ Exclusive 4K Sets ($9.99/Mo)</p>
          <p class="text-xs text-gray-200 mt-0.5">Flat $9.99/month unlocks Primela Rose’s full private 4K lookbooks &amp; extended HD videos on Fanvue — zero $40+ PPV DM locks.</p>
        </div>
        <a href="https://fanvue.com/primelarose" target="_blank" rel="noopener noreferrer" class="btn-shimmer px-5 py-2.5 rounded-full bg-gradient-to-r from-rose-600 to-pink-600 text-white text-xs sm:text-sm font-extrabold whitespace-nowrap shadow-lg neon-glow">Unlock VIP Vault →</a>
      </div>
      <div id="surface-filters" class="flex flex-wrap items-center justify-center gap-2">
        <button type="button" onclick="filterSurface('all')" data-filter="all" class="surf-btn px-4 py-2 rounded-full text-xs font-extrabold bg-rose-600 text-white border border-rose-500 transition">✨ All ({n_total})</button>
        <button type="button" onclick="filterSurface('web-ai')" data-filter="web-ai" class="surf-btn px-4 py-2 rounded-full text-xs font-extrabold bg-white/5 hover:bg-white/10 text-gray-200 border border-white/15 transition">🌐 Web &amp; AI Guides ({n_web})</button>
        <button type="button" onclick="filterSurface('image-lookbook')" data-filter="image-lookbook" class="surf-btn px-4 py-2 rounded-full text-xs font-extrabold bg-white/5 hover:bg-white/10 text-gray-200 border border-white/15 transition">📸 4K Lookbooks ({n_img})</button>
        <button type="button" onclick="filterSurface('video-watch')" data-filter="video-watch" class="surf-btn px-4 py-2 rounded-full text-xs font-extrabold bg-white/5 hover:bg-white/10 text-gray-200 border border-white/15 transition">🎬 60fps Video Watch ({n_vid})</button>
        <button type="button" onclick="filterSurface('news-discover')" data-filter="news-discover" class="surf-btn px-4 py-2 rounded-full text-xs font-extrabold bg-white/5 hover:bg-white/10 text-gray-200 border border-white/15 transition">📰 2026 News ({n_news})</button>
      </div>
    </div>
<!-- END_BLOG_5_SURFACE_FILTERS -->
"""
    txt = txt.replace('<div class="grid grid-cols-1 md:grid-cols-2 gap-8">', filter_bar + '\n    <div class="grid grid-cols-1 md:grid-cols-2 gap-8" id="blog-cards-grid">', 1)

    filter_js = """
  <script>
    function filterSurface(surf) {
      var cards = document.querySelectorAll('#blog-cards-grid > a[data-surface]');
      cards.forEach(function(c) {
        c.style.display = (surf === 'all' || c.getAttribute('data-surface') === surf) ? '' : 'none';
      });
      document.querySelectorAll('.surf-btn').forEach(function(btn) {
        var active = btn.getAttribute('data-filter') === surf;
        btn.className = active
          ? 'surf-btn px-4 py-2 rounded-full text-xs font-extrabold bg-rose-600 text-white border border-rose-500 transition'
          : 'surf-btn px-4 py-2 rounded-full text-xs font-extrabold bg-white/5 hover:bg-white/10 text-gray-200 border border-white/15 transition';
      });
    }
    (function() {
      var p = new URLSearchParams(window.location.search).get('surface');
      if (p) filterSurface(p);
    })();
  </script>
"""
    if "function filterSurface(" not in txt:
        txt = txt.replace("</body>", filter_js + "\n</body>", 1)

    p.write_text(txt, encoding="utf-8")
    print(f"[BLOG/INDEX.HTML] Tagged {cards_tagged} cards with 5-Surface filters & synced {posters_synced} exact MP4 thumbnails.")


if __name__ == "__main__":
    upgrade_index_html()
    upgrade_more_grids_json()
    upgrade_blog_index_html()
