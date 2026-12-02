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

empty_rows = []
hour_counts = {}
for i, row in enumerate(rows[1:], start=2):
    status = row[col_status].strip() if len(row) > col_status else ""
    body   = row[col_body].strip()   if len(row) > col_body   else ""
    sched  = row[col_sched].strip()  if len(row) > col_sched  else ""

    # 12/3以降・投稿前で空欄
    dt = None
    for fmt in ("%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(sched, fmt).replace(tzinfo=JST)
            break
        except: pass

    if status == "投稿前" and dt and dt >= CUTOFF:
        h = dt.hour
        hour_counts[h] = hour_counts.get(h, 0) + 1
        if not body:
            empty_rows.append(f"行{i}: {sched} ({status}) body=空")

print(f"=== 12/3以降・投稿前 時間別カウント ===")
for h in sorted(hour_counts):
    print(f"  {h:02d}時: {hour_counts[h]}件")
print(f"\n=== 空欄の投稿文 ===")
for r in empty_rows[:20]:
    print(r)
print(f"計 {len(empty_rows)} 件空欄")
