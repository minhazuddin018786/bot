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
# RSS & Scrap Feeds
# ============================
rss_feeds = {
    "Kaler Kantho": "https://www.kalerkantho.com/rss.xml"
}

scrap_feeds = {
    "Prothom Alo": "https://www.prothomalo.com/",
    "Daily Star": "https://bangla.thedailystar.net/todays-news",
    "Jugantor": "https://www.jugantor.com/latest/",
    "Daily Inqilab": "https://dailyinqilab.com/archive",
    "The Dhaka Post": "https://www.dhakapost.com/latest-news",
    "Bangladesh Pratidin": "https://www.bd-pratidin.com/online/todaynews",
    "The Daily Ittefaq": "https://www.ittefaq.com.bd/latest-news"
}

posted = set()

# ============================
# Summary ফাংশন (Scrap)
# ============================
def get_summary(link, max_lines=5):
    try:
        res = requests.get(link, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        paragraphs = [p.get_text(strip=True) for p in soup.select("p") if p.get_text(strip=True)]
        if paragraphs:
            lines = paragraphs[0].split('. ')
            return '. '.join(lines[:max_lines])
    except Exception as e:
        print(f"❌ Error fetching summary: {e}")
    return ""


# ============================
# Scrap থেকে নিউজ
# ============================
async def fetch_news(source, url):
    news_items = []
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        if source == "Prothom Alo":
            selector = "h2.title a, h3 a"
        elif "thedailystar" in url:
            selector = "h3 a"
        elif "jugantor" in url:
            selector = ".leadnews h2 a, .top-news h2 a"
        elif "dailyinqilab" in url:
            selector = ".post-title a"
        elif "dhakapost" in url:
            selector = ".title a"
        elif "bd-pratidin" in url:
            selector = "ul.featured_news_list li a"
        elif "ittefaq" in url:
            selector = "h2.title a"
        else:
            selector = "a"

        for article in soup.select(selector)[:3]:
            title = article.get_text(strip=True)
            link = article["href"]
            if not link.startswith("http"):
                link = url.rstrip('/') + link
            summary = get_summary(link)
            news_items.append({"title": title, "summary": summary})

    except Exception as e:
        print(f"❌ Error fetching {source}: {e}")
    return news_items


# ============================
# RSS থেকে Kaler Kantho
# ============================
async def fetch_rss_news(source, url):
    news_items = []
    try:
        feed = feedparser.parse(url)
        for entry in feed.entries[:3]:
            news_items.append({"title": entry.title, "summary": ""})
    except Exception as e:
        print(f"❌ Error in RSS {source}: {e}")
    return news_items


# ============================
# মূল লুপ
# ============================
async def main():
    while True:
        # RSS নিউজ (Kaler Kantho)
        for source, url in rss_feeds.items():
            news_entries = await fetch_rss_news(source, url)
            for entry in news_entries:
                identifier = entry['title'] + source
                if identifier not in posted:
                    message = f"📰 {entry['title']}\n\n {source}"
                    await bot.send_message(chat_id=CHANNEL_ID, text=message)
                    posted.add(identifier)

        # Scrap নিউজ (Prothom Alo + বাকিগুলো)
        for source, url in scrap_feeds.items():
            news_entries = await fetch_news(source, url)
            for entry in news_entries:
                identifier = entry['title'] + source
                if identifier not in posted:
                    message = (
                        f"📰 {entry['title']}\n\n"
                        f"{entry['summary']}\n\n"
                        f" {source}"
                    )
                    await bot.send_message(chat_id=CHANNEL_ID, text=message)
                    posted.add(identifier)

        await asyncio.sleep(100)  


if __name__ == "__main__":
    asyncio.run(main())
