import gspread
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

def test_full_flow():
    try:
        print("1. Test připojení ke Google Sheets...")
        gc = gspread.service_account(filename='credentials.json')
        sh = gc.open("Obory+Influ")
        ws_n = sh.get_worksheet(0)
        ws_i = sh.get_worksheet(1)
        ws_ig = sh.worksheet("Ignored")
        print(f"   - OK: Připojeno k '{sh.title}'")
        
        print("2. Test čtení dat...")
        row = ws_n.row_values(1)
        print(f"   - OK: První řádek: {row}")
        
        print("3. Test zápisu (vložím a hned smažu testovací řádek)...")
        test_url = "https://www.youtube.com/test_test_test"
        ws_ig.append_row([test_url])
        time.sleep(1)
        cells = ws_ig.find(test_url)
        if cells:
            ws_ig.delete_rows(cells.row)
            print("   - OK: Zápis i mazání funguje.")
        
        print("\n--- TEST ÚSPĚŠNÝ: Propojení s tabulkou je 100% v pořádku ---")
        
    except Exception as e:
        print(f"\n--- CHYBA PŘI TESTU: {e} ---")

if __name__ == "__main__":
    test_full_flow()
