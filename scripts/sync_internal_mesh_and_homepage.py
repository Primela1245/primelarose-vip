#!/usr/bin/env python3
"""
Clean Artist Hub Internal Cross-Linking Mesh & Latest-Guides Sync for https://primelarose.com (Dec 15, 2026 Reset).
- Strictly syncs ONLY clean indexable pages (skips all noindex pages!).
- Updates ONLY brand-new non-watch pages that do not yet have START_INTERNAL_CROSS_LINK_MESH (preserves Zero-Edit Freeze!).
- ZERO SafeSearch triggers, ZERO Fanvue spam, ZERO 200-link homepage directory dump!
"""
import html
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BLOG_DIR = REPO / "blog"
INDEX_HTML = REPO / "index.html"

CORE_PILLARS = [
    ("/blog/ai-singer-singing-girl-virtual-pop-star-primela-rose/", "🎤 AI Singing Girl & Virtual Pop Star Studio Performance"),
    ("/blog/infinitetalk-audio-scale-settings-guide-singing-lip-sync-2026/", "🎛️ InfiniteTalk Audio Scale Settings Guide (2026)"),
    ("/blog/most-realistic-ai-girls-virtual-influencers-models-ranked/", "✨ Most Realistic AI Influencers & Virtual Models (2026)"),
    ("/blog/black-spider-girl-symbiote-cosplay-braces-superhero-lookbook/", "🕷️ Black Suit Spider-Girl Cosplay 4K Lookbook"),
    ("/blog/best-60fps-ai-video-generators-wan-kling-infinitetalk/", "🎬 Best 60fps AI Video Generators (Wan, Kling & InfiniteTalk)"),
    ("/blog/chinese-ulzzang-douyin-makeup-manhua-lashes-guide/", "💄 Chinese Ulzzang & Douyin Makeup + Manhua Lashes Guide"),
]


def extract_post_meta(post_file: Path) -> dict | None:
    slug = post_file.parent.name
    if slug.startswith("tiktok-"):
        return None
    txt = post_file.read_text(encoding="utf-8", errors="ignore")
    if "noindex" in txt[:8000].lower():
        return None
    url = f"/blog/{slug}/"
    m_title = re.search(r"<title>([^<]+)</title>", txt, re.I)
    raw_title = html.unescape(m_title.group(1).strip()) if m_title else slug
    short_title = re.sub(r"\s*\|\s*Primela Rose.*$", "", raw_title).strip()
    m_desc = re.search(r'<meta\s+name="description"\s+content="([^"]+)"', txt, re.I)
    desc = html.unescape(m_desc.group(1).strip()) if m_desc else short_title
    m_img = re.search(r'<meta\s+property="og:image"\s+content="https://primelarose\.com([^"]+)"', txt, re.I)
    img = m_img.group(1).strip() if m_img else "/assets/avatar.jpg"
    return {"slug": slug, "url": url, "title": short_title, "desc": desc, "img": img, "path": post_file}


def main():
    rss_txt = (REPO / "rss.xml").read_text(encoding="utf-8")
    ordered_slugs = []
    for m in re.finditer(r"<link>https://primelarose\.com/blog/([a-z0-9\-]+)/</link>", rss_txt):
        s = m.group(1)
        if s not in ordered_slugs:
            ordered_slugs.append(s)

    all_meta = {}
    for p in sorted(BLOG_DIR.glob("*/index.html")):
        meta = extract_post_meta(p)
        if meta:
            all_meta[meta["slug"]] = meta

    ordered_posts = [all_meta[s] for s in ordered_slugs if s in all_meta]
    for s, meta in all_meta.items():
        if meta not in ordered_posts:
            ordered_posts.append(meta)

    n_total = len(ordered_posts)
    print(f"[MESH] Found {n_total} clean indexable Artist Hub pages.")

    updated_count = 0
    for i, post in enumerate(ordered_posts):
        ptxt = post["path"].read_text(encoding="utf-8")
        if 'data-page-type="video-watch"' in ptxt[:400] or "<video" in ptxt.lower():
            cleaned = re.sub(
                r"\s*<!-- START_INTERNAL_CROSS_LINK_MESH -->[\s\S]*?<!-- END_INTERNAL_CROSS_LINK_MESH -->",
                "",
                ptxt,
                count=1,
            )
            if cleaned != ptxt:
                post["path"].write_text(cleaned, encoding="utf-8")
                updated_count += 1
            continue
        if "<!-- START_INTERNAL_CROSS_LINK_MESH -->" in ptxt:
            continue

        chosen = []
        used_urls = {post["url"]}
        for p_url, p_label in CORE_PILLARS:
            if p_url not in used_urls and len(chosen) < 4:
                chosen.append((p_url, p_label))
                used_urls.add(p_url)
        for step in [1, 3, 7, 11]:
            if n_total > 1 and len(chosen) < 6:
                nb = ordered_posts[(i + step) % n_total]
                if nb["url"] not in used_urls:
                    chosen.append((nb["url"], f"📖 {nb['title']}"))
                    used_urls.add(nb["url"])

        link_items = [
            f"""        <a href="{u}" class="p-3.5 rounded-2xl bg-white/5 hover:bg-rose-500/20 border border-white/10 hover:border-rose-500/40 text-white transition flex items-center justify-between">
          <span class="line-clamp-1">{html.escape(lbl)}</span>
          <span class="text-rose-400 ml-2 flex-shrink-0">→</span>
        </a>"""
            for u, lbl in chosen[:6]
        ]

        mesh_block = f"""<!-- START_INTERNAL_CROSS_LINK_MESH -->
    <section class="my-10 p-6 sm:p-8 rounded-3xl glass-card border border-rose-500/30 bg-gradient-to-br from-rose-950/20 via-dark-900/90 to-dark-950">
      <div class="flex items-center gap-2 text-rose-400 text-xs font-extrabold uppercase tracking-wider mb-2">
        <span>✨ Related Music, Tutorials &amp; Lookbooks</span>
      </div>
      <h2 class="text-xl sm:text-2xl font-display font-extrabold text-white mb-4">
        Explore Primela Rose’s Studio Performances &amp; Creator Guides
      </h2>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs sm:text-sm font-bold">
{chr(10).join(link_items)}
      </div>
    </section>
    <!-- END_INTERNAL_CROSS_LINK_MESH -->"""

        if '<section class="mt-12 pt-8 border-t border-white/10">' in ptxt:
            new_ptxt = ptxt.replace('<section class="mt-12 pt-8 border-t border-white/10">', mesh_block + '\n\n    <section class="mt-12 pt-8 border-t border-white/10">', 1)
        elif '<section class="mt-14 pt-8 border-t border-white/10">' in ptxt:
            new_ptxt = ptxt.replace('<section class="mt-14 pt-8 border-t border-white/10">', mesh_block + '\n\n    <section class="mt-14 pt-8 border-t border-white/10">', 1)
        elif "</article>" in ptxt:
            new_ptxt = ptxt.replace("</article>", mesh_block + "\n  </article>", 1)
        elif "</main>" in ptxt:
            new_ptxt = ptxt.replace("</main>", mesh_block + "\n  </main>", 1)
        else:
            new_ptxt = ptxt

        if new_ptxt != ptxt:
            post["path"].write_text(new_ptxt, encoding="utf-8")
            updated_count += 1

    print(f"[MESH] Injected/updated clean 6-Guide Mesh across {updated_count} / {n_total} indexable blog posts.")


if __name__ == "__main__":
    main()
