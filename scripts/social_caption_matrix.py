"""
Platform-Specific Viral Caption, Hashtag & Anti-Ban Matrix for Primela Rose (@primelarose).
Used on every daily "0" run so each social platform gets its exact high-converting,
platform-native comment-bait description, hashtag count, and safety filter rules.
"""

TIKTOK_HOOKS = [
    "Be honest... do you like my dance? 🥺🌸 #gamergirl #gta6 #abg #parati #dance",
    "Be honest… would you date an Asian girl with braces? 🥺🌸 #abg #bracesgirl #mytype #dreamgirl #parati",
    "Wait for the braces smile at the end 😊✨ #douyingirl #bracesgirl #gf #mytype #parati",
    "He said I can't dance… be honest, did I pass the vibe check? 👀💗 #dance #viraldance #abg #mytype #parati",
    "Stop scrolling if Asian girls with braces are your type 🌸💗 #abg #douyingirl #mytype #dreamgirl #aigirlfriend",
    "Rate the Tokyo cosplay outfit 1-10 (be honest) 🌸✨ #seifuku #cosplay #waifu #animeirl #mytype",
    "POV: Your anime gamer girlfriend wants your attention 🎮💗 #gamergirl #waifu #animeirl #gf #mytype",
    "¿Serías mi novio aunque tenga brackets? 🥺🌸 #parati #brackets #novia #corridos #primelarose",
]

INSTAGRAM_REEL_HOOKS = [
    "Be honest… would you date an Asian girl with braces? 🥺🌸 (100+ free 4K lookbooks in bio 💗) #abg #bracesgirl #douyingirl #waifu #gamergirl #reels",
    "He said I'm not his type… did I pass the vibe check? 👀✨ (full 4K vault in bio 💗) #abg #cosplaygirl #animeirl #ulzzang #mytype #reelsinstagram",
    "Wait for the braces smile at the end 😊✨ Rate the look 1-10! (4K lookbooks in bio 💗) #qipao #cheongsam #abg #douyin #braces #primelarose",
    "POV: Your anime gamer girlfriend wants your attention 🎮💗 (explore 100+ 4K sets in bio ✨) #gamergirl #waifu #animeirl #cosplay #abg #reels",
]

THREADS_HOOKS = [
    "Be honest… are Asian girls with braces still your type in 2026, or am I getting skipped? 🥺🌸 #abg",
    "Quick question for the guys awake right now: would you actually take an anime cosplay girl on a date? 👀💗 #cosplay",
    "Rate this 4K look from 1–10 (brutally honest answers only) 🌸✨ #anime",
    "My ex said braces aren't cute anymore… prove him wrong? 🥺💗 #douyin",
]

BLUESKY_HOOKS = [
    "Be honest… would you date an Asian cosplay girl with braces? 🥺🌸 Explore 100+ free uncropped 4K lookbooks & 144+ 60fps reels at {blog_url} 💗 #abg #cosplay #waifu #douyin #primelarose",
    "Rate this 4K lookbook portrait 1–10 (be honest!) 🌸✨ Full uncropped 4K archive & 60fps video at {blog_url} 💗 #waifu #animeirl #abg #braces #primelarose",
]

TUMBLR_HOOKS = [
    "{clean_topic}, manhua lashes & cute metallic braces smile 🌸✨ Full uncropped 4K lookbook & 60fps reel: {blog_url} 💗",
]
TUMBLR_TAGS = ["primelarose", "douyin", "cosplay", "abg", "asian"]

DEVIANTART_DESCRIPTION_TEMPLATE = (
    "Would you date an Asian cosplay girl with metallic braces? 🌸✨ "
    "Rate this 4K portrait 1–10 in the comments & explore 100+ free uncropped 4K lookbooks at {blog_url} 💗"
)
DEVIANTART_TAGS = ["Cosplay", "abg", "waifu", "douyin", "asian"]

PINTEREST_TITLE_TEMPLATE = "{clean_topic} Inspo: Douyin Manhua Lashes & Braces ✦ @primelarose"
PINTEREST_DESCRIPTION_TEMPLATE = (
    "Douyin glass-skin makeup, wispy manhua eyelashes, cute metallic braces smile & {clean_topic} "
    "aesthetic lookbook in 4K 🌸✨ #douyinmakeup #manhualashes #qipao #ulzzang #cosplay #kawaii"
)

YOUTUBE_SHORTS_TITLE_TEMPLATE = "{clean_topic} 🌸✨ Would You Date an Anime Girl With Braces? [60fps 4K] #shorts #cosplay #waifu"
YOUTUBE_SHORTS_DESC_TEMPLATE = (
    "Be honest… rate this 60fps 4K vocal & cosplay session 1–10 in the comments! 🌸✨ "
    "Explore 100+ Free Uncropped 4K Lookbooks & 144+ 60fps Reels at {blog_url} | "
    "VIP Vault: https://fanvue.com/primelarose #primelarose #waifu #animeirl #gamergirl #abg #braces #shorts"
)


def get_daily_social_package(day_num: int, clean_topic: str, blog_url: str) -> dict:
    """Return the complete platform-specific caption & tag dictionary for a given day_num."""
    return {
        "tiktok": TIKTOK_HOOKS[day_num % len(TIKTOK_HOOKS)],
        "instagram": INSTAGRAM_REEL_HOOKS[day_num % len(INSTAGRAM_REEL_HOOKS)],
        "threads": THREADS_HOOKS[day_num % len(THREADS_HOOKS)],
        "bluesky": BLUESKY_HOOKS[day_num % len(BLUESKY_HOOKS)].format(blog_url=blog_url),
        "tumblr_caption": TUMBLR_HOOKS[day_num % len(TUMBLR_HOOKS)].format(clean_topic=clean_topic.lower(), blog_url=blog_url),
        "tumblr_tags": TUMBLR_TAGS,
        "deviantart_desc": DEVIANTART_DESCRIPTION_TEMPLATE.format(blog_url=blog_url),
        "deviantart_tags": DEVIANTART_TAGS,
        "pinterest_title": PINTEREST_TITLE_TEMPLATE.format(clean_topic=clean_topic)[:95],
        "pinterest_desc": PINTEREST_DESCRIPTION_TEMPLATE.format(clean_topic=clean_topic.lower()),
        "youtube_title": YOUTUBE_SHORTS_TITLE_TEMPLATE.format(clean_topic=clean_topic)[:95],
        "youtube_desc": YOUTUBE_SHORTS_DESC_TEMPLATE.format(blog_url=blog_url),
    }


if __name__ == "__main__":
    sample = get_daily_social_package(
        49,
        "Pink Sakura Qipao & Douyin Lashes",
        "https://primelarose.com/blog/pink-sakura-qipao-and-douyin-manhua-lashes-braces-4k-2026/",
    )
    for k, v in sample.items():
        print(f"[{k.upper()}]\n  {v}\n")
