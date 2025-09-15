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
# শুধু RSS থাকবে
# ============================
rss_feeds = {
    "Prothom Alo": "https://www.prothomalo.com/feed/",
    "Kaler Kantho": "https://www.kalerkantho.com/rss.xml"
}

# ============================
# শুধু স্ক্র্যাপ করতে হবে
# ============================
scrap_feeds = {
    "Daily Star": "https://bangla.thedailystar.net/",
    "Jugantor": "https://www.jugantor.com/",
    "Daily Inqilab": "https://dailyinqilab.com/",
    "The Dhaka Post": "https://www.dhakapost.com/",
    "Bangladesh Pratidin": "https://www.bd-pratidin.com/",
    "The Daily Ittefaq": "https://www.ittefaq.com.bd/"
}

posted = set()

# ============================
# স্ক্র্যাপিং ফাংশন
# ============================
async def fetch_news(source, url):
    news_items = []
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        if "thedailystar" in url:
            for article in soup.select("h3 a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                if not link.startswith("http"):
                    link = "https://bangla.thedailystar.net" + link
                news_items.append({"title": title, "link": link})

        elif "jugantor" in url:
            for article in soup.select(".leadnews h2 a, .top-news h2 a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                news_items.append({"title": title, "link": link})

        elif "dailyinqilab" in url:
            for article in soup.select(".post-title a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                news_items.append({"title": title, "link": link})

        elif "dhakapost" in url:
            for article in soup.select(".title a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                news_items.append({"title": title, "link": link})

        elif "bd-pratidin" in url:
            for article in soup.select("ul.featured_news_list li a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                news_items.append({"title": title, "link": link})

        elif "ittefaq" in url:
            for article in soup.select("h2.title a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                news_items.append({"title": title, "link": link})

    except Exception as e:
        print(f"❌ Error fetching {source}: {e}")
    return news_items


# ============================
# মূল লুপ
# ============================
async def main():
    while True:
        # RSS ফিড থেকে নিউজ
        for source, url in rss_feeds.items():
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries[:3]:
                    if entry.link not in posted:
                        message = f"📰 {entry.title}\n📌 Source: {source}\n🔗 {entry.link}"
                        await bot.send_message(chat_id=CHANNEL_ID, text=message)
                        posted.add(entry.link)
            except Exception as e:
                print(f"❌ Error in RSS {source}: {e}")

        # শুধু স্ক্র্যাপিং করা নিউজ
        for source, url in scrap_feeds.items():
            news_entries = await fetch_news(source, url)
            for entry in news_entries:
                if entry["link"] not in posted:
                    message = f"📰 {entry['title']}\n📌 Source: {source}\n🔗 {entry['link']}"
                    await bot.send_message(chat_id=CHANNEL_ID, text=message)
                    posted.add(entry["link"])

        await asyncio.sleep(300)  # প্রতি ৫ মিনিটে নতুন খবর চেক করবে


if __name__ == "__main__":
    asyncio.run(main())
