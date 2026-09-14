import gspread
from playwright.sync_api import sync_playwright
import time, re, sys

sys.stdout.reconfigure(encoding='utf-8')

def parse_subscribers(sub_text):
    if not sub_text: return 0
    sub_text = sub_text.lower().replace(',', '').replace(' ', '')
    multiplier = 1
    if 'k' in sub_text: multiplier = 1000; sub_text = sub_text.replace('k', '')
    elif 'm' in sub_text: multiplier = 1000000; sub_text = sub_text.replace('m', '')
    try:
        m = re.search(r"(\d+(\.\d+)?)", sub_text)
        return float(m.group(1)) * multiplier if m else 0
    except: return 0

def parse_views(view_text):
    if not view_text: return 0
    view_text = view_text.lower().replace(',', '').replace('views', '').replace(' ', '')
    multiplier = 1
    if 'k' in view_text: multiplier = 1000; view_text = view_text.replace('k', '')
    elif 'm' in view_text: multiplier = 1000000; view_text = view_text.replace('m', '')
    try:
        m = re.search(r"(\d+(\.\d+)?)", view_text)
        return float(m.group(1)) * multiplier if m else 0
    except: return 0

def is_recent_enough(date_text):
    date_text = date_text.lower()
    if any(x in date_text for x in ['second', 'minute', 'hour', 'day', 'week']): return True
    if 'month' in date_text:
        m = re.search(r'(\d+)', date_text)
        return int(m.group(1)) <= 2 if m else True
    return False

def check_activity(context, url, niche):
    page = context.new_page()
    reason = ""
    try:
        base = url.split('/videos')[0]
        # 1. Kontrola relevance (About sekce)
        page.goto(f"{base}/about", wait_until="domcontentloaded", timeout=20000)
        time.sleep(2)
        
        t = ""
        t_el = page.query_selector("ytd-channel-name #text")
        if t_el: t = t_el.inner_text().lower()
        
        d = ""
        # YouTube občas mění ID pro description
        d_el = page.query_selector("#description-container") or page.query_selector("#description") or page.query_selector("yt-formatted-string#description")
        if d_el: d = d_el.inner_text().lower()
        
        relevant = any(kw in t or kw in d for kw in niche.lower().split() if len(kw) > 2)
        if not relevant:
            return False, "Nerelevantní (popis/název)"

        # 2. Kontrola videí (Aktivita)
        page.goto(f"{base}/videos", wait_until="networkidle", timeout=20000)
        time.sleep(3)
        vids = page.query_selector_all("ytd-rich-grid-media") or page.query_selector_all("ytd-grid-video-renderer")
        if not vids:
            return False, "Žádná videa"
        
        m = vids[0].query_selector("#metadata-line")
        if not m: return False, "Chybí metadata"
        s = m.query_selector_all("span")
        if len(s) < 2: return False, "Chybí info o views/datu"
        
        v_val = parse_views(s[0].inner_text())
        r_val = is_recent_enough(s[1].inner_text())
        
        if v_val < 200: return False, f"Málo views ({int(v_val)})"
        if not r_val: return False, f"Staré video ({s[1].inner_text()})"
        
        return True, "OK"
    except Exception as e:
        return False, f"Chyba: {str(e)[:30]}"
    finally: page.close()


def scrape_youtube(niche, ex, ig):
    new_c, new_i = [], []
    print(f"\n--- HLEDÁM: {niche} ---")
    start, count = time.time(), 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/119.0.0.0 Safari/537.36")
        page = context.new_page()
        page.goto(f"https://www.youtube.com/results?search_query={niche}&sp=EgIQAg%253D%253D&hl=en&gl=US", timeout=30000)
        try:
            page.wait_for_selector("button[aria-label='Accept all']", timeout=5000)
            page.click("button[aria-label='Accept all']")
            time.sleep(1)
        except: pass
        while count < 500 and (time.time() - start < 1800):
            try: page.wait_for_selector("ytd-channel-renderer", timeout=10000)
            except: break
            all_ch = page.query_selector_all("ytd-channel-renderer")
            current_batch = all_ch[count:]
            if not current_batch:
                page.mouse.wheel(0, 3000); time.sleep(3)
                if len(page.query_selector_all("ytd-channel-renderer")) <= count: break
                continue
            for ch in current_batch:
                if count >= 500 or (time.time() - start > 1800): break
                count += 1
                try:
                    url_el = ch.query_selector("a#main-link")
                    if not url_el: continue
                    url = "https://www.youtube.com" + url_el.get_attribute("href")
                    if url in ex or url in ig: continue
                    sub_el = ch.query_selector("#subscribers")
                    if not sub_el: continue
                    subs = parse_subscribers(sub_el.inner_text())
                    if subs >= 1000:
                        print(f"[{count}] Prověřuji: {url}")
                        is_ok, reason = check_activity(context, url, niche)
                        if is_ok:
                            new_c.append(url); ex.add(url); print(f"   [+] OK")
                        else:
                            new_i.append([url, reason]); ig.add(url); print(f"   [-] Ignorováno: {reason}")
                    else:
                        new_i.append([url, f"Málo subs ({int(subs)})"]); ig.add(url)
                except: pass
            page.mouse.wheel(0, 4000); time.sleep(2)
        browser.close()
    return new_c, new_i

def main():
    try:
        gc = gspread.service_account(filename='credentials.json')
        sh = gc.open("Obory+Influ")
        ws_n, ws_i, ws_ig = sh.get_worksheet(0), sh.get_worksheet(1), sh.worksheet("Ignored")
        ex = set(ws_i.col_values(1))
        ig = set(ws_ig.col_values(1))
        for i, row in enumerate(ws_n.get_all_values()):
            if not row or (len(row) > 1 and row[1].upper() == "OK"): continue
            nc, ni = scrape_youtube(row[0], ex, ig)
            if nc: ws_i.append_rows([[u] for u in nc])
            if ni:
                for chunk in [ni[x:x+100] for x in range(0, len(ni), 100)]:
                    ws_ig.append_rows(chunk)
            ws_n.update_cell(i + 1, 2, "OK"); time.sleep(2)
    except Exception as e: print(f"Kritická chyba: {e}")

if __name__ == "__main__": main()
