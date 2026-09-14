from playwright.sync_api import sync_playwright
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

def debug_youtube():
    niche = "Construction"
    print(f"--- DEBUG YOUTUBE: {niche} ---")
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True) # Zkusíme headless pro debug
            context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/119.0.0.0 Safari/537.36")
            page = context.new_page()
            
            url = f"https://www.youtube.com/results?search_query={niche}&sp=EgIQAg%253D%253D&hl=en&gl=US"
            print(f"Otevírám: {url}")
            page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Zkusíme cookies
            try:
                page.click("button[aria-label='Accept all']", timeout=5000)
                print("Cookies OK")
            except:
                print("Cookies nenalezeny/nepotřebné")

            page.wait_for_selector("ytd-channel-renderer", timeout=15000)
            channels = page.query_selector_all("ytd-channel-renderer")
            print(f"Nalezeno kanálů: {len(channels)}")
            
            if channels:
                ch = channels[0]
                url_el = ch.query_selector("a#main-link")
                if url_el:
                    href = url_el.get_attribute("href")
                    channel_url = "https://www.youtube.com" + href
                    print(f"Prověřuji první kanál: {channel_url}")
                    
                    # Test kontroly aktivity (zkráceně)
                    page.goto(f"{channel_url}/videos", wait_until="domcontentloaded", timeout=15000)
                    time.sleep(2)
                    sel = "ytd-rich-grid-media"
                    first_vid = page.query_selector(sel)
                    if first_vid:
                        print("První video nalezeno na kanálu.")
                    else:
                        print("Video sekce nenalezena nebo je prázdná.")
            
            browser.close()
            print("--- DEBUG YOUTUBE HOTOV ---")
        except Exception as e:
            print(f"Chyba při debugování YouTube: {e}")

if __name__ == "__main__":
    debug_youtube()
