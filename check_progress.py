import gspread
import sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    gc = gspread.service_account(filename='credentials.json')
    sh = gc.open("Obory+Influ")
    ws_niche = sh.get_worksheet(0)
    ws_influ = sh.get_worksheet(1)
    ws_ignored = sh.worksheet("Ignored")
    
    niches = ws_niche.get_all_values()
    ok_count = sum(1 for row in niches if len(row) > 1 and row[1].upper() == "OK")
    influ_urls = ws_influ.col_values(1)
    ignored_urls = ws_ignored.col_values(1)
    
    print(f"--- AKTUÁLNÍ STAV ---")
    print(f"Celkem oborů: {len(niches)}")
    print(f"Dokončeno (OK): {ok_count}")
    print(f"Zbývá: {len(niches) - ok_count}")
    print(f"Nalezených influencerů: {len(influ_urls)}")
    print(f"Ignorovaných kanálů (v seznamu): {len(ignored_urls)}")
    
    if len(influ_urls) > 1:
        print(f"Poslední přidaný influencer: {influ_urls[-1]}")
        
except Exception as e:
    print(f"Chyba při kontrole stavu: {e}")
