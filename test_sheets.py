import gspread
import sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    gc = gspread.service_account(filename='credentials.json')
    sh = gc.open("Obory+Influ")
    print(f"Úspěch! Tabulka '{sh.title}' nalezena.")
    ws1 = sh.get_worksheet(0)
    ws2 = sh.get_worksheet(1)
    ws3 = sh.worksheet("Ignored")
    print(f"Listy: 1. {ws1.title}, 2. {ws2.title}, 3. {ws3.title}")
    obory = ws1.col_values(1)
    print(f"Počet oborů k práci: {len(obory)}")
except Exception as e:
    print(f"Chyba při testu: {e}")
