from playwright.sync_api import sync_playwright
import sys
sys.stdout.reconfigure(encoding='utf-8')

def test_scrape():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        print("Jdu na YouTube...")
        page.goto("https://www.youtube.com/results?search_query=fitness&sp=EgIQAg%253D%253D&hl=en&gl=US")
        try:
            page.click("button[aria-label='Accept all']", timeout=5000)
            print("Cookies potvrzeny.")
        except:
            pass
        
        page.wait_for_selector("ytd-channel-renderer", timeout=10000)
        channels = page.query_selector_all("ytd-channel-renderer")
        print(f"Nalezeno {len(channels)} kanálů pro 'fitness'.")
        
        if channels:
            c = channels[0]
            name = c.query_selector("#text").inner_text()
            subs = c.query_selector("#subscribers").inner_text()
            url = "https://www.youtube.com" + c.query_selector("a#main-link").get_attribute("href")
            print(f"První nalezený: {name} | {subs} | {url}")
            
        browser.close()

if __name__ == "__main__":
    test_scrape()
