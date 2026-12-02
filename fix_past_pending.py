import os, json, gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
import pytz

SPREADSHEET_ID = os.environ["SPREADSHEET_ID"]
creds_json = json.loads(os.environ["GOOGLE_CREDENTIALS_JSON"])
creds = Credentials.from_service_account_info(creds_json, scopes=["https://www.googleapis.com/auth/spreadsheets"])
gc = gspread.authorize(creds)
sh = gc.open_by_key(SPREADSHEET_ID)
sheet = sh.get_worksheet(0)
rows = sheet.get_all_values()

JST = pytz.timezone("Asia/Tokyo")
NOW = datetime.now(JST).replace(hour=0, minute=0, second=0, microsecond=0)

headers = rows[0]
col_sched  = headers.index("投稿日時")
col_status = headers.index("状態")

past_pending = []
for i, row in enumerate(rows[1:], start=2):
    status = row[col_status].strip() if len(row) > col_status else ""
    sched  = row[col_sched].strip()  if len(row) > col_sched  else ""
    if status != "投稿前" or not sched:
        continue
    for fmt in ("%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M"):
        try:
            dt = JST.localize(datetime.strptime(sched, fmt))
            break
        except:
            dt = None
    if dt and dt < NOW:
        past_pending.append(i)

print(f"過去日付で投稿前: {len(past_pending)}件")
if not past_pending:
    print("対象なし")
else:
    # 状態を「スキップ」に更新
    updates = []
    col_letter = chr(65 + col_status)
    for row_i in past_pending:
        updates.append({"range": f"{sheet.title}!{col_letter}{row_i}", "values": [["スキップ"]]})
    for start in range(0, len(updates), 100):
        batch = updates[start:start+100]
        sheet.spreadsheet.values_batch_update({
            "valueInputOption": "USER_ENTERED",
            "data": [{"range": u["range"], "values": u["values"]} for u in batch]
        })
    print(f"✅ {len(past_pending)}件を「スキップ」に変更しました")
