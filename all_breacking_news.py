import feedparser
import asyncio
from telegram import Bot


TOKEN = "8166030548:AAFuuT7JiD1A_7DLYwJv5S8-_h9kjiI6ef8"
CHANNEL_ID = "@AllBreakingNews_bot"

bot = Bot(token=TOKEN)


rss_feeds = {
    "Prothom Alo": "https://www.prothomalo.com/feed/",
    "Kaler Kantho": "https://www.kalerkantho.com/rss.xml"
}



posted = set()

async def main():
    while True:
        for source, url in rss_feeds.items():
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries[:3]:
                    if entry.link not in posted:
                        message = f"📰 {entry.title}\n📌 Source: {source}\n🔗 {entry.link}"
                        await bot.send_message(chat_id=CHANNEL_ID, text=message)
                        posted.add(entry.link)
            except Exception as e:
                print(f"Error in {source}: {e}")
        await asyncio.sleep(60)  

if __name__ == "__main__":
    asyncio.run(main())
