import os
import re
import glob
import json
import html
import shutil
import subprocess
from datetime import datetime
from PIL import Image

ROOT = r"C:\Users\prime\.gemini\antigravity\scratch\primelarose-vip"
os.chdir(ROOT)


def clean_text(s: str) -> str:
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def slugify_high_traffic(title_h1: str, fallback_slug: str) -> str:
    """Turn the page's high-traffic H1 keyword title into a clean, keyword-rich filename slug."""
    # Remove quotes and brackets content like [2026 4K Edition] if overly long, keep main search keywords
    s = title_h1.lower()
    s = s.replace("nier:automata", "nier-automata").replace("re:zero", "re-zero").replace("k/da", "kda").replace("d.va", "dva")
    # Strip trailing "| primela rose..."
    s = re.sub(r"\|.*$", "", s)
    # Extract alphanumeric tokens
    tokens = re.findall(r"[a-z0-9]+", s)
    stop = {"the", "and", "for", "with", "from", "into", "why", "how", "what", "edition", "guide", "set"}
    filtered = []
    for t in tokens:
        if t in stop and len(filtered) >= 4:
            continue
        if t not in filtered or t in {"4k", "irl", "cosplay", "ai", "girl"}:
            filtered.append(t)
        if len(filtered) >= 10:
            break
    slug_out = "-".join(filtered).strip("-")
    if len(slug_out) < 12:
        slug_out = fallback_slug
    if not slug_out.endswith("-4k"):
        slug_out += "-4k"
    return slug_out


def build_exif_bytes(title: str, keywords: str, desc: str) -> bytes:
    """Build valid binary EXIF header with ImageDescription, Artist, Copyright, XPTitle, XPKeywords, XPSubject."""
    im_exif = Image.Exif()
    # Standard ASCII EXIF tags (must be ASCII-safe strings for standard TIFF tags)
    ascii_title = title.encode("ascii", "ignore").decode("ascii")
    ascii_desc = desc.encode("ascii", "ignore").decode("ascii")
    im_exif[0x010E] = ascii_desc[:240]  # ImageDescription
    im_exif[0x013B] = "Primela Rose (@primelarose) - https://primelarose.com"  # Artist
    im_exif[0x8298] = "Copyright 2026 Primela Rose (primelarose.com)"  # Copyright
    # Windows/Google UTF-16LE XP tags
    im_exif[0x9C9B] = (title[:180] + "\x00").encode("utf-16le")  # XPTitle
    im_exif[0x9C9C] = (desc[:240] + "\x00").encode("utf-16le")  # XPComment
    im_exif[0x9C9D] = ("Primela Rose (@primelarose)\x00").encode("utf-16le")  # XPAuthor
    im_exif[0x9C9E] = (keywords[:240] + "\x00").encode("utf-16le")  # XPKeywords
    im_exif[0x9C9F] = (title[:180] + "\x00").encode("utf-16le")  # XPSubject
    return im_exif.tobytes()


blogs = sorted(glob.glob("blog/*/index.html"))
used_img_filenames = set()
mp4_metadata_map = {}  # rel_mp4 -> (high_traffic_title, high_traffic_keywords, high_traffic_desc)
sitemap_entries = []
renamed_imgs = 0
exif_embedded = 0

for idx, b_path in enumerate(blogs):
    txt = open(b_path, encoding="utf-8", errors="ignore").read()
    slug = b_path.replace("\\", "/").split("/")[1]
    page_url = f"https://primelarose.com/blog/{slug}/"

    m_h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", txt, re.S)
    h1_text = clean_text(m_h1.group(1)) if m_h1 else slug
    m_desc = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', txt)
    desc_text = clean_text(m_desc.group(1)) if m_desc else h1_text
    m_kw = re.search(r'<meta\s+name="keywords"\s+content="([^"]*)"', txt)
    kw_text = clean_text(m_kw.group(1)) if m_kw else h1_text

    m_date = re.search(r'"(?:uploadDate|datePublished)"\s*:\s*"(\d{4}-\d{2}-\d{2}[^"]*)"', txt)
    pub_date = m_date.group(1) if m_date else "2026-11-28T08:00:00-08:00"
    if "T" not in pub_date:
        pub_date += "T08:00:00-08:00"

    # 1. Determine high-traffic keyword image filename for this page
    kw_img_stem = slugify_high_traffic(h1_text, slug)
    if kw_img_stem in used_img_filenames:
        kw_img_stem = f"{kw_img_stem}-{idx+1}"
    used_img_filenames.add(kw_img_stem)

    new_rel_img = f"/assets/media/lookbook/{kw_img_stem}.jpg"
    new_disk_img = new_rel_img.lstrip("/")
    new_abs_img = f"https://primelarose.com{new_rel_img}"

    # Find current primary image on disk
    old_slug_disk = f"assets/media/lookbook/{slug}-4k.jpg"
    m_curr_img = re.search(r'id="primary-lookbook-image"[^>]+src="https://primelarose\.com(/assets/media/[^"]+)"', txt)
    curr_disk = m_curr_img.group(1).lstrip("/") if m_curr_img else old_slug_disk
    if not os.path.exists(curr_disk):
        curr_disk = old_slug_disk
    if not os.path.exists(curr_disk):
        m_p_fb = re.search(r'poster="https://primelarose\.com(/assets/media/[^"]+)"', txt)
        curr_disk = m_p_fb.group(1).lstrip("/") if (m_p_fb and os.path.exists(m_p_fb.group(1).lstrip("/"))) else "assets/avatar.jpg"

    # Write high-traffic keyword JPEG with embedded binary EXIF metadata
    exif_bytes = build_exif_bytes(h1_text, kw_text, desc_text)
    with Image.open(curr_disk) as im:
        im = im.convert("RGB")
        w_img, h_img = im.size
        im.save(new_disk_img, "JPEG", quality=88, optimize=True, progressive=True, exif=exif_bytes)
    exif_embedded += 1

    # Also embed EXIF into old_slug_disk if different, or remove old tiktok-* named lookbook jpgs so repo stays clean
    if old_slug_disk != new_disk_img and os.path.exists(old_slug_disk):
        if os.path.basename(old_slug_disk).startswith("tiktok-"):
            os.remove(old_slug_disk)
            renamed_imgs += 1
        else:
            shutil.copy2(new_disk_img, old_slug_disk)

    # 2. Find this page's self-hosted MP4 and record the highest-traffic title/keywords for it
    m_mp4 = re.search(r'id="watch-native-video"[^>]+src="https://primelarose\.com(/assets/media/[^"]+\.mp4)"', txt)
    if not m_mp4:
        m_mp4 = re.search(r'https://primelarose\.com(/assets/media/[^\s"\'<>]+\.mp4)', txt)
    rel_mp4 = m_mp4.group(1) if m_mp4 else "/assets/media/day48/primela-rose-hot-realistic-ai-girl-and-full-body-4k-photos-2026-reel.mp4"
    abs_mp4 = f"https://primelarose.com{rel_mp4}"

    m_poster = re.search(r'id="watch-native-video"[^>]+poster="(https://primelarose\.com/assets/media/[^"]+)"', txt)
    abs_poster = m_poster.group(1) if m_poster else new_abs_img

    # Prefer non-tiktok slug pages as the primary metadata owner for shared MP4s, or assign if not yet in map
    if rel_mp4 not in mp4_metadata_map or not slug.startswith("tiktok-"):
        mp4_metadata_map[rel_mp4] = (h1_text, kw_text, desc_text)

    # 3. Update HTML references to the new high-traffic keyword image URL & update <video title="..." aria-label="...">
    old_abs_slug_img = f"https://primelarose.com/assets/media/lookbook/{slug}-4k.jpg"
    txt = txt.replace(old_abs_slug_img, new_abs_img)
    if m_curr_img:
        txt = txt.replace(f"https://primelarose.com{m_curr_img.group(1)}", new_abs_img)

    esc_h1 = html.escape(h1_text, quote=True)
    esc_alt = html.escape(f"{h1_text} — Full-Body 4K Portrait of Primela Rose (@primelarose)", quote=True)

    # Ensure <video id="watch-native-video"> has both title and aria-label set to the high-traffic keyword H1
    txt = re.sub(
        r'(<video\b[^>]*id="watch-native-video"[^>]*?)title="[^"]*"',
        rf'\1title="{esc_h1}" aria-label="{esc_h1}"',
        txt,
        count=1,
    )

    # Ensure <img id="primary-lookbook-image"> has src, alt, title set to the high-traffic keyword
    txt = re.sub(
        r'(<img\b[^>]*id="primary-lookbook-image"[^>]*?)src="[^"]*"',
        rf'\1src="{new_abs_img}"',
        txt,
        count=1,
    )
    txt = re.sub(
        r'(<img\b[^>]*id="primary-lookbook-image"[^>]*?)alt="[^"]*"',
        rf'\1alt="{esc_alt}"',
        txt,
        count=1,
    )
    txt = re.sub(
        r'(<img\b[^>]*id="primary-lookbook-image"[^>]*?)title="[^"]*"',
        rf'\1title="{esc_h1} | 4K Lookbook"',
        txt,
        count=1,
    )

    # Update JSON-LD blocks so ImageObject.contentUrl, BlogPosting.image, and VideoObject.name match the new high-traffic keyword URL
    ld_matches = list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S))
    parsed_blocks = []
    for m_ld in ld_matches:
        try:
            data = json.loads(m_ld.group(1).strip())
        except Exception:
            continue
        if isinstance(data, dict):
            t = data.get("@type")
            if t == "ImageObject":
                data["contentUrl"] = new_abs_img
                data["url"] = new_abs_img
                data["thumbnailUrl"] = new_abs_img
                data["name"] = f"{h1_text} | 4K Lookbook"
                data["caption"] = f"{h1_text} — Full-Body 4K Portrait of Primela Rose (@primelarose)"
                data["description"] = desc_text
            elif t == "BlogPosting":
                data["image"] = [new_abs_img] if 'data-page-type=' in txt[:300] else [new_abs_img, abs_poster]
                data["headline"] = h1_text
                data["description"] = desc_text
                data["keywords"] = kw_text
            elif t == "VideoObject":
                data.pop("embedUrl", None)
                data["name"] = h1_text
                data["description"] = desc_text
        parsed_blocks.append(data)

    txt = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", txt, flags=re.S)
    new_ld_scripts = "\n".join(
        f'  <script type="application/ld+json">{json.dumps(b, ensure_ascii=False, separators=(",", ":"))}</script>'
        for b in parsed_blocks
    )
    txt = txt.replace("</head>", "\n" + new_ld_scripts + "\n</head>", 1)

    with open(b_path, "w", encoding="utf-8") as f:
        f.write(txt)

    page_imgs = [new_abs_img]
    for s in re.findall(r'<img\b[^>]+src="(https://primelarose\.com/assets/media/[^"]+)"', txt):
        s_clean = s.split("?")[0]
        if "avatar.jpg" not in s_clean and s_clean not in page_imgs:
            page_imgs.append(s_clean)

    has_video = ("<video" in txt) and ('data-page-type="web-ai"' not in txt) and ('data-page-type="image-lookbook"' not in txt) and ('data-page-type="news-discover"' not in txt)
    sitemap_entries.append(
        {
            "loc": page_url,
            "lastmod": datetime.now().strftime("%Y-%m-%dT%H:%M:%S-08:00"),
            "has_video": has_video,
            "thumb": abs_poster,
            "title": h1_text,
            "desc": desc_text,
            "content_loc": abs_mp4,
            "pub_date": pub_date,
            "images": page_imgs[:10],
        }
    )

print(
    f"[IMAGES] Embedded EXIF metadata (Title, Keywords, Description, Artist, Copyright) into {exif_embedded}/294 4K JPEGs and renamed {renamed_imgs} generic tiktok-* image filenames to high-traffic keyword filenames."
)

# 4. Embed binary MP4 container metadata (title, artist, comment, description, copyright) into all 144 self-hosted .mp4 files
all_mp4s = sorted(glob.glob("assets/media/**/*.mp4", recursive=True))
mp4_tagged = 0
for m_disk in all_mp4s:
    rel_m = "/" + m_disk.replace("\\", "/")
    if rel_m in mp4_metadata_map:
        v_title, v_kw, v_desc = mp4_metadata_map[rel_m]
    else:
        stem_words = os.path.splitext(os.path.basename(m_disk))[0].replace("-", " ").title()
        v_title = f"{stem_words} — 60fps 4K Video | Primela Rose (@primelarose)"
        v_kw = "ai girl photo full body, 4k lookbook girls, hot realistic ai girl, primela rose 60fps video"
        v_desc = v_title

    tmp_mp4 = m_disk + ".meta.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            m_disk,
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            "-metadata",
            f"title={v_title}",
            "-metadata",
            "artist=Primela Rose (@primelarose) - https://primelarose.com",
            "-metadata",
            f"comment={v_kw}",
            "-metadata",
            f"description={v_desc}",
            "-metadata",
            "copyright=Copyright 2026 Primela Rose (primelarose.com)",
            tmp_mp4,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    os.replace(tmp_mp4, m_disk)
    mp4_tagged += 1

print(f"[VIDEOS] Embedded binary MP4 container metadata (title, artist, comment/keywords, description, copyright + faststart) into {mp4_tagged}/{len(all_mp4s)} MP4 video files.")


# 5. Rebuild sitemap.xml with all updated high-traffic keyword <image:loc> URLs and <video:title>/<video:description>
def xml_esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


now_iso = datetime.now().strftime("%Y-%m-%dT%H:%M:%S-08:00")
total_sm_images = 0
sm_lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
    '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"',
    '        xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">',
    "  <url>",
    "    <loc>https://primelarose.com/</loc>",
    f"    <lastmod>{now_iso}</lastmod>",
    "    <changefreq>daily</changefreq>",
    "    <priority>1.0</priority>",
]

for e in sitemap_entries[-12:]:
    sm_lines.extend(
        [
            "    <image:image>",
            f"      <image:loc>{xml_esc(e['images'][0])}</image:loc>",
            "    </image:image>",
        ]
    )
    total_sm_images += 1

sm_lines.extend(
    [
        "  </url>",
        "  <url>",
        "    <loc>https://primelarose.com/blog/</loc>",
        f"    <lastmod>{now_iso}</lastmod>",
        "    <changefreq>daily</changefreq>",
        "    <priority>0.9</priority>",
        "  </url>",
    ]
)

total_sm_videos = 0
for e in sitemap_entries:
    sm_lines.extend(
        [
            "  <url>",
            f"    <loc>{xml_esc(e['loc'])}</loc>",
            f"    <lastmod>{xml_esc(e['lastmod'])}</lastmod>",
            "    <changefreq>weekly</changefreq>",
            "    <priority>0.8</priority>",
        ]
    )
    for im_url in e["images"]:
        sm_lines.extend(
            [
                "    <image:image>",
                f"      <image:loc>{xml_esc(im_url)}</image:loc>",
                "    </image:image>",
            ]
        )
        total_sm_images += 1

    if e.get("has_video") and e.get("content_loc"):
        sm_lines.extend(
            [
                "    <video:video>",
                f"      <video:thumbnail_loc>{xml_esc(e['thumb'])}</video:thumbnail_loc>",
                f"      <video:title>{xml_esc(e['title'])}</video:title>",
                f"      <video:description>{xml_esc(e['desc'])}</video:description>",
                f"      <video:content_loc>{xml_esc(e['content_loc'])}</video:content_loc>",
                "      <video:duration>8</video:duration>",
                f"      <video:publication_date>{xml_esc(e['pub_date'])}</video:publication_date>",
                "      <video:family_friendly>yes</video:family_friendly>",
                "    </video:video>",
            ]
        )
        total_sm_videos += 1

    sm_lines.append("  </url>")

sm_lines.append("</urlset>\n")
open("sitemap.xml", "w", encoding="utf-8").write("\n".join(sm_lines))
print(f"[SITEMAP] Updated sitemap.xml with {len(sitemap_entries) + 2} URLs, {total_sm_images} <image:loc> entries, and {total_sm_videos} <video:video> entries.")
