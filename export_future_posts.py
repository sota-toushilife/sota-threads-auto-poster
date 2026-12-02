"""12/3以降の投稿前の投稿を出力"""
import os, json, gspread
from datetime import datetime, timezone, timedelta
from google.oauth2.service_account import Credentials

SPREADSHEET_ID = os.environ["SPREADSHEET_ID"]
GOOGLE_CREDENTIALS_JSON = os.environ["GOOGLE_CREDENTIALS_JSON"]
JST = timezone(timedelta(hours=9))
CUTOFF = datetime(2026, 12, 3, 0, 0, tzinfo=JST)

creds = Credentials.from_service_account_info(
    json.loads(GOOGLE_CREDENTIALS_JSON),
    scopes=["https://www.googleapis.com/auth/spreadsheets","https://www.googleapis.com/auth/drive"]
)
sheet = gspread.authorize(creds).open_by_key(SPREADSHEET_ID).sheet1
rows = sheet.get_all_values()
header = rows[0]
col_sched  = header.index("投稿日時")
col_status = header.index("状態")
col_body   = header.index("投稿文")
col_weekday= header.index("曜日")

result = []
for i, row in enumerate(rows[1:], start=2):
    status = row[col_status].strip() if len(row)>col_status else ""
    if status != "投稿前": continue
    sched_str = row[col_sched].strip() if len(row)>col_sched else ""
    body = row[col_body].strip() if len(row)>col_body else ""
    for fmt in ("%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(sched_str, fmt).replace(tzinfo=JST)
            break
        except: dt = None
    if dt is None or dt < CUTOFF: continue
    result.append({"row": i, "sched": sched_str, "body": body[:80]})

print(f"12/3以降の投稿前: {len(result)}件")
for r in result[:20]:
    print(f'  行{r["row"]} {r["sched"]}: {repr(r["body"][:60])}')
