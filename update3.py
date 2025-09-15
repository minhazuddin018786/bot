import asyncio
from telegram import Bot
import requests
from bs4 import BeautifulSoup
import feedparser

# ============================
# BOT CONFIG
# ============================
TOKEN = "8166030548:AAFuuT7JiD1A_7DLYwJv5S8-_h9kjiI6ef8"
CHANNEL_ID = "@AllBreakingNews_bot"
bot = Bot(token=TOKEN)

# ============================
# RSS ফিড
# ============================
rss_feeds = {
    "Prothom Alo": "https://www.prothomalo.com/feed/",
    "Kaler Kantho": "https://www.kalerkantho.com/rss.xml",
    "Daily Star": "https://bangla.thedailystar.net/rss.xml",
    "The Daily Ittefaq": "https://www.ittefaq.com.bd/rss.xml"
}

posted = set()


# ============================
# পেজ থেকে প্রথম প্যারাগ্রাফ বের করা
# ============================
def get_first_paragraph(url, lines=5):
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        # সব প্যারাগ্রাফ বের করো
        paragraphs = [p.get_text(strip=True) for p in soup.select("p") if p.get_text(strip=True)]
        if paragraphs:
            # প্রথম প্যারাগ্রাফ থেকে সর্বোচ্চ ৫ লাইন
            para_lines = paragraphs[0].split("\n")
            return "\n".join(para_lines[:lines])
    except Exception as e:
        print(f"❌ Error fetching paragraph: {e}")
    return None


# ============================
# মূল লুপ
# ============================
async def main():
    while True:
        for source, url in rss_feeds.items():
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries[:3]:
                    if entry.link not in posted:
                        summary = None

                        # Prothom Alo & Kaler Kantho -> summary থাকলে ব্যবহার
                        if "prothomalo" in url or "kalerkantho" in url:
                            summary = getattr(entry, "summary", None)

                        # Daily Star & Ittefaq -> summary না থাকলে প্রথম প্যারাগ্রাফ থেকে
                        if not summary and ("thedailystar" in url or "ittefaq" in url):
                            summary = get_first_paragraph(entry.link, lines=5)

                        # যদি summary একদম না পাওয়া যায়
                        if not summary:
                            message = f"📰 {entry.title}\n📌 Source: {source}"
                        else:
                            message = f"📰 {entry.title}\n{summary}\n📌 Source: {source}"

                        await bot.send_message(chat_id=CHANNEL_ID, text=message)
                        posted.add(entry.link)

            except Exception as e:
                print(f"❌ Error in RSS {source}: {e}")

        await asyncio.sleep(300)  # প্রতি ৫ মিনিটে নতুন খবর চেক করবে


if __name__ == "__main__":
    asyncio.run(main())
