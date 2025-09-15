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
    "Kaler Kantho": "https://www.kalerkantho.com/",
    "Daily Star": "https://bangla.thedailystar.net/",
    "Jugantor": "https://www.jugantor.com/",
    "Daily Inqilab": "https://dailyinqilab.com/",
    "The Dhaka Post": "https://www.dhakapost.com/",
    "Bangladesh Pratidin": "https://www.bd-pratidin.com/",
    "The Daily Ittefaq": "https://www.ittefaq.com.bd/"
}

posted = set()

# ============================
# সারাংশ বা fallback প্যারাগ্রাফ আনার ফাংশন
# ============================
def get_summary_or_paragraph(link):
    try:
        res = requests.get(link, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        # প্রথম প্যারাগ্রাফ টেনে আনা
        paragraphs = [p.get_text(strip=True) for p in soup.select("p") if p.get_text(strip=True)]
        if paragraphs:
            summary = " ".join(paragraphs[0].split()[:50])  # প্রায় ৫ লাইন
            return summary
    except Exception as e:
        print(f"❌ Error fetching summary: {e}")
    return None  # কিছুই না পেলে None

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
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

        elif "kalerkantho" in url:
            for article in soup.select("h2.title a, .top-news h2 a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

        elif "thedailystar" in url:
            for article in soup.select("h3 a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                if not link.startswith("http"):
                    link = "https://bangla.thedailystar.net" + link
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

        elif "jugantor" in url:
            for article in soup.select(".leadnews h2 a, .top-news h2 a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

        elif "dailyinqilab" in url:
            for article in soup.select(".post-title a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

        elif "dhakapost" in url:
            for article in soup.select(".title a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

        elif "bd-pratidin" in url:
            for article in soup.select("ul.featured_news_list li a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

        elif "ittefaq" in url:
            for article in soup.select("h2.title a")[:3]:
                title = article.get_text(strip=True)
                link = article["href"]
                summary = get_summary_or_paragraph(link)
                news_items.append({"title": title, "summary": summary})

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
                    if entry['summary']:  # summary বা fallback প্যারাগ্রাফ পেলে
                        message = (
                            f"📰 {entry['title']}\n\n"
                            f"📝 {entry['summary']}\n\n"
                            f"📌 Source: {source}"
                        )
                    else:  # একদম কিছুই না পেলে
                        message = (
                            f"📰 {entry['title']}\n\n"
                            f"📌 Source: {source}"
                        )
                    await bot.send_message(chat_id=CHANNEL_ID, text=message)
                    posted.add(identifier)

        await asyncio.sleep(300)  # প্রতি ৫ মিনিটে নতুন খবর চেক করবে


if __name__ == "__main__":
    asyncio.run(main())
