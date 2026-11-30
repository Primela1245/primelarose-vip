import json
import sys
import urllib.request
import urllib.error
from datetime import datetime, date

BOT_TOKEN = "9075170569:AAExvm6teZumvuM4pa4_5CDV8lnnWAf02ns"
DEFAULT_CHAT_ID = "8382985037"

COOLDOWN_START = date(2026, 11, 29)
SAFE_POST_DATE = date(2026, 12, 14)

MASTER_REMINDER_HTML = """🌸 <b>PRIMELA ROSE (@primelarose) — TIKTOK 14-DAY COOLDOWN &amp; GOLDEN META REMINDER</b> 🌸

🗓 <b>COOLDOWN SCHEDULE (DO NOT POST ON TIKTOK YET):</b>
• <b>Last Appeal Rejection Logged:</b> Sunday, Nov 29, 2026 (4:45 PM)
• <b>14-Day Cooldown Window:</b> Nov 30 – Dec 13, 2026
• 🟢 <b>SAFE TO POST AGAIN ON:</b> <b>Monday, December 14, 2026</b>
<i>(24/7 Cloud Watchdog is active — you will automatically get an alert here on Dec 13 &amp; Dec 14 even if your PC is turned off!)</i>

⚠️ <b>THE 4 GOLDEN ANTI-BAN META RULES (NEVER FORGET):</b>
1️⃣ <b>NEVER CLICK APPEAL (100% TRAP):</b> You will 100% always lose an appeal on an AI girl video — even if TikTok says "appeal to restore." Losing an appeal logs a formal Community Guidelines violation in <i>Account Updates</i> and resets your 14-day cooldown back to Day 1. <b>Never appeal — it is NEVER worth the risk!</b>
2️⃣ <b>NEVER DELETE A VIDEO:</b> Deleting videos damages your TikTok account trust score.
3️⃣ <b>THE META = SET TO "ONLY ME" (PRIVATE):</b> If any video gets <i>"Not eligible for recommendations / For You feed"</i> or stalls out, immediately switch privacy to <b>"Only me"</b> and leave it alone.
4️⃣ <b>GROK $30/MO VIRAL VIDEO FORMULA:</b>
• Always generate in a <b>Real 3D Bedroom / Mirror Selfie / Gaming Desk Background</b> (NEVER solid white or blank studio backgrounds!).
• Keep shoulders/collarbone covered on TikTok (button-up shirt, oversized hoodie, sweater, gaming jersey + braces/glasses).
• Drop your 6s Grok clip in chat before uploading so we stretch it to <b>0:08s</b> with smooth handheld gimbal sway &amp; strip 100% of the AI metadata (<code>-map_metadata -1</code>).

🔥 <b>YOUR 8 VIRAL COPY-PASTE TIKTOK CAPTIONS &amp; HASHTAGS (TAP TO COPY ON DEC 14+):</b>

1️⃣ <b>The Braces Question Hook:</b>
<code>Be honest… would you date an Asian girl with braces? 🥺🌸 #abg #bracesgirl #mytype #dreamgirl #parati</code>

2️⃣ <b>The "Wait for the Smile" Retention Hack:</b>
<code>Wait for the braces smile at the end 😊✨ #douyingirl #bracesgirl #gf #mytype #parati</code>

3️⃣ <b>The Universal Dance Video Hook:</b>
<code>He said I can't dance… be honest, did I pass the vibe check? 👀💗 #dance #viraldance #abg #mytype #parati</code>

4️⃣ <b>The "I'm Your Type" Scroll-Stopper:</b>
<code>Stop scrolling if Asian girls with braces are your type 🌸💗 #abg #douyingirl #mytype #dreamgirl #aigirlfriend</code>

5️⃣ <b>The "1–10 Outfit Rating" Comment Bait:</b>
<code>Rate the outfit 1-10 (be honest) 🌸✨ #cosplay #waifu #animeirl #mytype #parati</code>

6️⃣ <b>The "Gamer Girlfriend POV" Hook:</b>
<code>POV: Your anime gamer girlfriend wants your attention 🎮💗 #gamergirl #waifu #animeirl #gf #mytype</code>

7️⃣ <b>The Spanish / Latin Viral Bait (#1 Comment Driver):</b>
<code>¿Serías mi novio aunque tenga brackets? 🥺🌸 #parati #brackets #novia #chica #primelarose</code>

8️⃣ <b>The "Late Night FYP" Hook:</b>
<code>You scrolled this far… does that mean I'm your type? 👀✨ #mytype #dreamgirl #abg #gf #parati</code>"""


def get_chat_id():
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            for item in reversed(data.get("result", [])):
                msg = item.get("message") or item.get("my_chat_member") or {}
                chat = msg.get("chat", {})
                if chat.get("id"):
                    return str(chat["id"])
    except Exception as e:
        print(f"getUpdates warning: {e}")
    return DEFAULT_CHAT_ID


def send_telegram_message(text_html, chat_id=None):
    cid = chat_id or get_chat_id()
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": cid,
        "text": text_html,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            print("SENT_SUCCESS:", json.dumps(res))
            return True
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP_ERROR {e.code}: {err_body}")
        return False


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "now"
    today = date.today()
    days_left = (SAFE_POST_DATE - today).days

    if mode == "now":
        send_telegram_message(MASTER_REMINDER_HTML)
    elif mode == "daily_check":
        # Only send on milestone reminder days so there is zero daily spam:
        # 7 days left (Dec 7), 3 days left (Dec 11), 1 day left (Dec 13), and GO-LIVE DAY (Dec 14)
        if days_left in (7, 3, 1, 0):
            if days_left == 0:
                header = "🟢🎉 <b>TODAY IS DECEMBER 14, 2026 — YOUR 14-DAY TIKTOK COOLDOWN IS OFFICIALLY OVER!</b> 🎉🟢\n\nYou are cleared to post 1 Grok video today on <b>@primelarose</b>!\n\n"
            else:
                header = f"⏳ <b>TIKTOK COOLDOWN COUNTDOWN: {days_left} DAY(S) LEFT UNTIL DEC 14, 2026</b> ⏳\n\n"
            send_telegram_message(header + MASTER_REMINDER_HTML)
        else:
            print(f"Today is {today} ({days_left} days until {SAFE_POST_DATE}). No scheduled alert today (alerts fire at 7d, 3d, 1d, and 0d).")
