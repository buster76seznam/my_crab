import gspread
import sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    gc = gspread.service_account(filename='credentials.json')
    sh = gc.open("Obory+Influ")
    ws_ig = sh.worksheet("Ignored")
    ws_ig.clear()
    ws_ig.append_row(["URL", "Reason"]) # Hlavička
    print("List Ignored byl úspěšně vymazán.")
except Exception as e:
    print(f"Chyba: {e}")
