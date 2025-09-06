import asyncio
from playwright.async_api import async_playwright

async def scrape_infinite_scroll(url, max_scrolls=10, scroll_pause=1.5):
    data = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url)

        last_height = await page.evaluate("document.body.scrollHeight")

        for i in range(max_scrolls):
            print(f"Scrolling {i+1}/{max_scrolls}...")

            # Scroll to bottom
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight);")

            # Wait for new content
            await asyncio.sleep(scroll_pause)

            # Check if new content loaded
            new_height = await page.evaluate("document.body.scrollHeight")
            if new_height == last_height:
                print("Reached the end of content.")
                break
            last_height = new_height

        # Extract all quotes
        quotes = await page.query_selector_all(".quote span.text")
        for q in quotes:
            data.append(await q.inner_text())

        await browser.close()

    return data


async def main():
    url = "https://quotes.toscrape.com/scroll"
    scraped_data = await scrape_infinite_scroll(url, max_scrolls=15)
    print("Scraped quotes:")
    with open('quotes.txt', 'w') as f:
        for i, d in enumerate(scraped_data):
            print(f"{i}: {d}")
            f.write(d + '\n')


if __name__ == "__main__":
    asyncio.run(main())
