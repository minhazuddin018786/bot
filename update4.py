import asyncio
from telegram import Bot
import requests
from bs4 import BeautifulSoup

# ============================
# BOT CONFIG
# ============================
TOKEN = "8166030548:AAFuuT7JiD1A_7DLYwJv5S8-_h9kjiI6ef8"
CHANNEL_ID = "@AllBreakingNews_bot"
bot = Bot(token=TOKEN)

# ============================
# শুধু স্ক্র্যাপিং হবে
# ============================
scrap_feeds = {
    "Prothom Alo": "https://www.prothomalo.com/",
    "Kaler Kantho": "https://www.kalerkantho.com/rss.xml",
    "Daily Star": "https://bangla.thedailystar.net/todays-news",
    "Jugantor": "https://www.jugantor.com/latest/",
    "Daily Inqilab": "https://dailyinqilab.com/archive",
    "The Dhaka Post": "https://www.dhakapost.com/latest-news",
    "Bangladesh Pratidin": "https://www.bd-pratidin.com/online/todaynews",
    "The Daily Ittefaq": "https://www.ittefaq.com.bd/latest-news"
}

posted = set()

# ============================
# সারাংশ আনার ফাংশন (Prothom Alo)
# ============================
def get_summary(link, max_lines=5):
    try:
        res = requests.get(link, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        paragraphs = [p.get_text(strip=True) for p in soup.select("p") if p.get_text(strip=True)]
        if paragraphs:
            lines = paragraphs[0].split('. ')  # sentence-based approx 5 lines
            return '. '.join(lines[:max_lines])
    except Exception as e:
        print(f"❌ Error fetching summary: {e}")
    return ""


# ============================
# স্ক্র্যাপিং ফাংশন
# ============================
async def fetch_news(source, url):
    news_items = []
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        if "prothomalo" in url:
            for article in soup.select("h2.title a, h3 a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                if not link.startswith("http"):
                    link = "https://www.prothomalo.com" + link
                summary = get_summary(link)
                news_items.append({"title": title, "summary": summary})

        else:  # Prothom Alo ছাড়া বাকিগুলো → শুধুই টাইটেল + সোর্স
            if "kalerkantho" in url:
                selector = "h2.title a, .top-news h2 a"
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
                news_items.append({"title": title, "summary": ""})  # summary খালি

    except Exception as e:
        print(f"❌ Error fetching {source}: {e}")
    return news_items


# ============================
# মূল লুপ
# ============================
async def main():
    while True:
        for source, url in scrap_feeds.items():
            news_entries = await fetch_news(source, url)
            for entry in news_entries:
                identifier = entry['title'] + source
                if identifier not in posted:
                    if entry['summary']:  # Prothom Alo
                        message = (
                            f"📰 {entry['title']}\n\n"
                            f"{entry['summary']}\n\n"
                            f" Source: {source}"
                        )
                    else:  # বাকিগুলো শুধুই টাইটেল + সোর্স
                        message = (
                            f"📰 {entry['title']}\n\n"
                            f" Source: {source}"
                        )

                    await bot.send_message(chat_id=CHANNEL_ID, text=message)
                    posted.add(identifier)

        await asyncio.sleep(300)  # প্রতি ৫ মিনিটে চেক করবে


if __name__ == "__main__":
    asyncio.run(main())
