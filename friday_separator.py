# friday_separator.py
import gspread
import json
import os
import pytz
from datetime import datetime

SPREADSHEET_ID = "1imp6Z_bzDeiJMT9bTapFEHoxUkeJLNyudt6qpVDzQs8"

def add_friday_separator():
    try:
        # Проверяем время
        moscow_tz = pytz.timezone('Europe/Moscow')
        now_moscow = datetime.now(moscow_tz)
        
        if now_moscow.weekday() == 4 and now_moscow.hour == 18 and now_moscow.minute == 0:
            # Подключаемся к Google Sheets
            if 'GOOGLE_CREDENTIALS' in os.environ:
                creds_json = json.loads(os.environ['GOOGLE_CREDENTIALS'])
                gc = gspread.service_account_from_dict(creds_json)
            else:
                gc = gspread.service_account(filename='credentials.json')
            
            sheet = gc.open_by_key(SPREADSHEET_ID).sheet1
            
            # Добавляем разделитель
            today = now_moscow.strftime("%d.%m.%Y")
            sheet.append_row(["", "", "", "", "", "", ""])
            sheet.append_row(["", "", f"🎮 ПЯТНИЦА {today}", "18:00 МСК", "", "", ""])
            sheet.append_row(["", "", "-", "-", "ШАХТА", "-", "-"])
            sheet.append_row(["", "", "", "", "", "", ""])
            
            print(f"✅ Пятничный разделитель добавлен: {today}")
            return True
    
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    return False

if __name__ == "__main__":
    add_friday_separator()
