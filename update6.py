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
# Summary ফাংশন
# ============================
def get_summary(link, source="", max_lines=5):
    try:
        res = requests.get(link, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        # Daily Star summary → <p class="intro">
        if source == "Daily Star":
            intro_p = soup.find("p", class_="intro")
            if intro_p:
                text = intro_p.get_text(strip=True)
                lines = text.split('. ')
                return '. '.join(lines[:max_lines])

        # Daily Inqilab summary → <p class="hidden-xs text-muted">
        if source == "Daily Inqilab":
            p_tag = soup.find("p", class_="hidden-xs text-muted")
            if p_tag:
                text = p_tag.get_text(strip=True)
                lines = text.split('. ')
                return '. '.join(lines[:max_lines])

        # Prothom Alo summary → story-body
        if source == "Prothom Alo":
            summery_div = soup.find("div", class_="story-body")
            if summery_div:
                paragraphs = [p.get_text(strip=True) for p in summery_div.find_all("p") if p.get_text(strip=True)]
                if paragraphs:
                    lines = paragraphs[0].split('. ')
                    return '. '.join(lines[:max_lines])

        # Ittefaq summary → single-post-content
        if source == "The Daily Ittefaq":
            article_div = soup.find("div", class_="single-post-content")
            if article_div:
                paragraphs = [p.get_text(strip=True) for p in article_div.find_all("p") if p.get_text(strip=True)]
                if paragraphs:
                    lines = paragraphs[0].split('. ')
                    return '. '.join(lines[:max_lines])

        # অন্যান্য সাইট
        paragraphs = [p.get_text(strip=True) for p in soup.select("p") if p.get_text(strip=True)]
        if paragraphs:
            lines = paragraphs[0].split('. ')
            return '. '.join(lines[:max_lines])

    except Exception as e:
        print(f"❌ Error fetching summary for {source}: {e}")
    return ""  # fallback

# ============================
# Scrap থেকে নিউজ
# ============================
async def fetch_news(source, url, limit=1):
    news_items = []
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        # Selector সেট করা
        if source == "Prothom Alo":
            selector = "h2.title a, h3 a"
            limit = 5  # সর্বশেষ ৫টি নিউজ
        elif source == "Daily Star":
            selector = "h3 a"
        elif source == "Daily Inqilab":
            selector = "h3 a.headline"
        elif "jugantor" in url:
            selector = ".leadnews h2 a, .top-news h2 a"
        elif "dhakapost" in url:
            selector = ".title a"
        elif "bd-pratidin" in url:
            selector = "ul.featured_news_list li a"
        elif "ittefaq" in url:
            selector = "h2.title a"
        else:
            selector = "a"

        for article in soup.select(selector)[:limit]:
            title = article.get_text(strip=True)
            link = article["href"]
            if not link.startswith("http"):
                link = url.rstrip('/') + link
            summary = get_summary(link, source)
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
        if feed.entries:
            entry = feed.entries[0]  # সর্বশেষ ১টি নিউজ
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
                    message = f"📰 {entry['title']}\n\n📌 Source: {source}"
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
                        f"📌 Source: {source}"
                    )
                    await bot.send_message(chat_id=CHANNEL_ID, text=message)
                    posted.add(identifier)

        await asyncio.sleep(300)  # প্রতি ৫ মিনিটে চেক করবে

if __name__ == "__main__":
    asyncio.run(main())
