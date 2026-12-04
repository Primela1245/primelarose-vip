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

🔥 <b>HUMAN WARM-UP &amp; "15 BEFORE / 15 AFTER" ANTI-ZERO-VIEW ROUTINE:</b>
• <b>Dec 10–13 (4-Day Re-Warmup, ZERO Posting):</b> Watch &amp; search ONLY your niche (<code>#abg</code>, <code>#douyin</code>, <code>#cosplay</code>, <code>#braces</code>, <code>#animeirl</code>) 20–30 min/day on your normal US IP (no VPN switches!) + save winning hooks to your Idea List.
• <b>Readiness Gate (Dec 13):</b> Check <i>Settings → Account status</i> &amp; confirm 90%+ of your FYP is your exact niche before posting.
• <b>Every Post on Dec 14+:</b> Scroll niche FYP <b>10–15 min BEFORE posting</b> → post 1 clean clip (<code>Life → Cool 25–35%</code>, <code>AI-generated content ON</code>, 5 hashtags, zero <code>.com</code> links) → scroll niche FYP <b>10–15 min AFTER posting</b> (never close app cold!).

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
        # 7d left (Dec 7), 4d left (Dec 10 = START 4-Day Re-Warmup!), 3d left (Dec 11 = Day 2 Search Niche),
        # 1d left (Dec 13 = FYP Readiness Gate Check), and GO-LIVE DAY (Dec 14 = 15-Before / Post / 15-After!)
        if days_left in (7, 4, 3, 1, 0):
            if days_left == 0:
                header = "🟢🎉 <b>TODAY IS DECEMBER 14, 2026 — COOLDOWN OVER! RUN THE 15-BEFORE / POST / 15-AFTER ROUTINE!</b> 🎉🟢\n\nScroll your niche FYP 10–15 min FIRST, post 1 clean Grok clip on <b>@primelarose</b>, then scroll 10–15 min AFTER!\n\n"
            elif days_left == 4:
                header = "🔥 <b>DEC 10 — START YOUR 4-DAY TIKTOK NICHE RE-WARMUP (4 DAYS UNTIL DEC 14)!</b> 🔥\n\n<b>Warmup Day 1:</b> Watch niche videos (#abg, #douyin, #cosplay, #braces) for 20–30 min naturally. ZERO posting &amp; no profile edits today!\n\n"
            elif days_left == 3:
                header = "🔥 <b>DEC 11 — TIKTOK WARMUP DAY 2 (3 DAYS UNTIL DEC 14)!</b> 🔥\n\n<b>Warmup Day 2:</b> Search exact niche keywords (douyin makeup, asian cosplay, braces girl) and watch ONLY niche videos for 20–30 min to lock your FYP!\n\n"
            elif days_left == 1:
                header = "⏳ <b>DEC 13 — FINAL WARMUP CHECK (1 DAY UNTIL DEC 14 GO-LIVE)!</b> ⏳\n\nCheck <i>Settings → Account status</i> &amp; verify 90%+ of your FYP is your exact niche (and save winning hooks to your Idea List)!\n\n"
            else:
                header = f"⏳ <b>TIKTOK COOLDOWN COUNTDOWN: {days_left} DAYS LEFT UNTIL DEC 14, 2026</b> ⏳\n\n"
            send_telegram_message(header + MASTER_REMINDER_HTML)
        else:
            print(f"Today is {today} ({days_left} days until {SAFE_POST_DATE}). No scheduled alert today (alerts fire at 7d, 4d, 3d, 1d, and 0d).")
