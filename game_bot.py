import gspread
import pandas as pd
import io
import os
import json
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Получение токена из переменных окружения
BOT_TOKEN = os.environ.get('BOT_TOKEN', '8510497078:AAFx6pcdwAowQiBKYGDUBKAvfbz8CZOEQgI')

# Настройки Google Таблиц
SPREADSHEET_ID = "1imp6Z_bzDeiJMT9bTapFEHoxUkeJLNyudt6qpVDzQs8"
SPREADSHEET_URL = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit"

# Специальные пользователи
ADMIN_ID = 948330128  # Твой ID
VIP_USERS = []  # Пока пустой список, можешь добавить ID VIP пользователей

# Поддержка языков
LANGUAGES = {
    'ru': {
        'start': "Привет, {name}! 🎮\n\nОтправь данные в формате:\n`ник бм_шахта бм_отряда`\n\nПример: `tipo_da 15,5 20,3`\n\n⚠️ *БМ шахта должна быть меньше БМ отряда!*",
        'help': "ℹ️ **Помощь по боту**\n\n**Формат данных:**\n`игровой_ник бм_шахта бм_отряда`\n\n**Примеры:**\n`tipo_da 15,5 20,3`\n`player123 100 150,5`\n\n**Правило:**\n⚠️ *БМ шахта должна быть меньше БМ отряда!*\n\n**Кнопки:**\n• 📝 Отправить данные - ввод данных\n• 📊 Мои данные - просмотр записей\n• 📤 Экспорт в Excel - скачать Excel\n• 🔗 Таблица - посмотреть общую таблицу\n• 🌐 Язык - сменить язык",
        'saved_admin': "🎯 **ШЕФ! Данные записаны!** 🎯\n👑 Ник: {nick}\n⚔️ БМ шахта: {num1}\n🛡️ БМ отряда: {num2}\n📊 Всего твоих записей: {count}\n✅ Проверка: {num1} < {num2}",
        'saved_vip': "⭐ **VIP-игрок!** ⭐\n🎮 Ник: {nick}\n💎 БМ шахта: {num1}\n💎 БМ отряда: {num2}\n🎪 Твоих записей: {count}\n✅ {num1} < {num2}",
        'saved_normal': "✅ Данные сохранены в Google Таблицы! 📊\n👤 Игровой ник: {nick}\n🔢 БМ шахта: {num1}\n🔢 БМ отряда: {num2}\n✅ Проверка: {num1} < {num2}\n📊 Всего записей: {count}",
        'error_format': "❌ Неправильный формат!\nИспользуй: `ник бм_шахта бм_отряда`\n\nПример: `tipo_da 15,5 20,3`",
        'error_validation': "❌ Ошибка проверки!\nБМ шахта ({num1}) должна быть **меньше** БМ отряда ({num2})!",
        'error_numbers': "❌ Ошибка в числах! Используй формат: `15,5` или `100`",
        'no_data': "📭 У тебя пока нет сохраненных данных\n\nНажми '📝 Отправить данные' чтобы добавить!",
        'stats': "📊 Твои данные ({count} записей):\n\n{records}\n\n🔗 Все данные в таблице: {url}",
        'export_no_data': "📭 Нет данных для экспорта",
        'export_success': "📊 Твои данные в Excel",
        'table_info': "📊 Google Таблица с данными:\n\n{url}\n\nЗдесь видны все сохраненные данные!",
        'button_send': "📝 Отправить данные",
        'button_stats': "📊 Мои данные",
        'button_export': "📤 Экспорт в Excel",
        'button_table': "🔗 Таблица",
        'button_lang': "🌐 Язык",
        'button_help': "ℹ️ Помощь",
        'lang_select': "🌐 Выберите язык:",
        'lang_changed': "✅ Язык изменен на Русский",
        'send_format': "Напиши данные в формате:\n`игровой_ник бм_шахта бм_отряда`\n\nПримеры:\n`tipo_da 15,5 20,3`\n`player123 100 150,5`\n\n📊 Данные сохраняются в Google Таблицы!\n⚠️ *БМ шахта должна быть меньше БМ отряда!*"
    },
    'en': {
        'start': "Hello, {name}! 🎮\n\nSend data in format:\n`nickname mine_bm squad_bm`\n\nExample: `tipo_da 15.5 20.3`\n\n⚠️ *Mine BM must be less than Squad BM!*",
        'help': "ℹ️ **Bot Help**\n\n**Data format:**\n`game_nickname mine_bm squad_bm`\n\n**Examples:**\n`tipo_da 15.5 20.3`\n`player123 100 150.5`\n\n**Rule:**\n⚠️ *Mine BM must be less than Squad BM!*\n\n**Buttons:**\n• 📝 Send data - input data\n• 📊 My data - view records\n• 📤 Export to Excel - download Excel\n• 🔗 Table - view common table\n• 🌐 Language - change language",
        'saved_admin': "🎯 **BOSS! Data recorded!** 🎯\n👑 Nick: {nick}\n⚔️ Mine BM: {num1}\n🛡️ Squad BM: {num2}\n📊 Your total records: {count}\n✅ Check: {num1} < {num2}",
        'saved_vip': "⭐ **VIP player!** ⭐\n🎮 Nick: {nick}\n💎 Mine BM: {num1}\n💎 Squad BM: {num2}\n🎪 Your records: {count}\n✅ {num1} < {num2}",
        'saved_normal': "✅ Data saved to Google Sheets! 📊\n👤 Game nickname: {nick}\n🔢 Mine BM: {num1}\n🔢 Squad BM: {num2}\n✅ Check: {num1} < {num2}\n📊 Total records: {count}",
        'error_format': "❌ Wrong format!\nUse: `nickname mine_bm squad_bm`\n\nExample: `tipo_da 15.5 20.3`",
        'error_validation': "❌ Validation error!\nMine BM ({num1}) must be **less** than Squad BM ({num2})!",
        'error_numbers': "❌ Error in numbers! Use format: `15.5` or `100`",
        'no_data': "📭 You have no saved data yet\n\nPress '📝 Send data' to add!",
        'stats': "📊 Your data ({count} records):\n\n{records}\n\n🔗 All data in table: {url}",
        'export_no_data': "📭 No data to export",
        'export_success': "📊 Your data in Excel",
        'table_info': "📊 Google Sheet with data:\n\n{url}\n\nAll saved data is here!",
        'button_send': "📝 Send data",
        'button_stats': "📊 My data",
        'button_export': "📤 Export to Excel",
        'button_table': "🔗 Table",
        'button_lang': "🌐 Language",
        'button_help': "ℹ️ Help",
        'lang_select': "🌐 Select language:",
        'lang_changed': "✅ Language changed to English",
        'send_format': "Write data in format:\n`game_nickname mine_bm squad_bm`\n\nExamples:\n`tipo_da 15.5 20.3`\n`player123 100 150.5`\n\n📊 Data saves to Google Sheets!\n⚠️ *Mine BM must be less than Squad BM!*"
    }
}

# Хранилища
user_languages = {}  # user_id -> language
user_data_storage = {}  # user_id -> list of records

# Функции для работы с языком
def get_user_language(user_id):
    return user_languages.get(user_id, 'ru')

def set_user_language(user_id, lang):
    user_languages[user_id] = lang

def t(user_id, key, **kwargs):
    """Получить текст на языке пользователя"""
    lang = get_user_language(user_id)
    text = LANGUAGES[lang].get(key, key)
    return text.format(**kwargs) if kwargs else text

# Клавиатуры
def get_main_keyboard(user_id):
    lang = get_user_language(user_id)
    keyboard = [
        [KeyboardButton(t(user_id, 'button_send'))],
        [KeyboardButton(t(user_id, 'button_stats')), KeyboardButton(t(user_id, 'button_export'))],
        [KeyboardButton(t(user_id, 'button_table')), KeyboardButton(t(user_id, 'button_lang'))],
        [KeyboardButton(t(user_id, 'button_help'))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_language_keyboard():
    keyboard = [
        [KeyboardButton("🇷🇺 Русский"), KeyboardButton("🇬🇧 English")],
        [KeyboardButton("🔙 Back")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# Инициализация Google Sheets
def init_google_sheets():
    try:
        if 'GOOGLE_CREDENTIALS' in os.environ:
            creds_json = json.loads(os.environ['GOOGLE_CREDENTIALS'])
            gc = gspread.service_account_from_dict(creds_json)
            print("✅ Using credentials from environment")
        else:
            gc = gspread.service_account(filename='credentials.json')
            print("✅ Using credentials from file")
        
        sheet = gc.open_by_key(SPREADSHEET_ID).sheet1
        existing_data = sheet.get_all_values()
        
        if not existing_data:
            sheet.append_row(['User ID', 'Username', 'First Name', 'Game Nickname', 'Number 1', 'Number 2', 'Timestamp'])
            print("✅ Created headers in empty table")
        else:
            print(f"✅ Google Sheets connected, {len(existing_data)-1} records in table")
        
        return sheet
    except Exception as e:
        print(f"❌ Error connecting to Google Sheets: {e}")
        return None

sheet = init_google_sheets()

def save_to_google_sheets(user_data, game_nickname, number1, number2):
    try:
        if sheet is not None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            sheet.append_row([
                str(user_data.id),
                user_data.username or "",
                user_data.first_name,
                game_nickname,
                number1,
                number2,
                timestamp
            ])
            print(f"✅ Data saved to Google Sheets: {user_data.username} | {game_nickname} | {number1} | {number2}")
            return True
        else:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print("═" * 60)
            print("📥 DATA FOR MANUAL COPYING:")
            print(f"👤 User ID: {user_data.id}")
            print(f"📛 Username: {user_data.username or 'None'}")
            print(f"👨‍💼 Name: {user_data.first_name}")
            print(f"🎮 Game nick: {game_nickname}")
            print(f"🔢 Mine BM: {number1}")
            print(f"🔢 Squad BM: {number2}")
            print(f"📅 Time: {timestamp}")
            print("═" * 60)
            return False
    except Exception as e:
        print(f"❌ Error saving to Google Sheets: {e}")
        return False

# Обработчики
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    status_text = "✅ Auto-save to Google Sheets enabled!" if sheet else "⚠️ Data saves locally"
    
    await update.message.reply_text(
        f"{status_text}\n\n" + t(user.id, 'start', name=user.first_name),
        reply_markup=get_main_keyboard(user.id),
        parse_mode='Markdown'
    )

async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    await update.message.reply_text(
        t(user.id, 'help'),
        reply_markup=get_main_keyboard(user.id),
        parse_mode='Markdown'
    )

async def send_data_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    await update.message.reply_text(
        t(user.id, 'send_format'),
        reply_markup=get_main_keyboard(user.id),
        parse_mode='Markdown'
    )

async def language_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    text = update.message.text
    
    if text == "🇷🇺 Русский":
        set_user_language(user.id, 'ru')
        await update.message.reply_text(t(user.id, 'lang_changed'), reply_markup=get_main_keyboard(user.id))
    elif text == "🇬🇧 English":
        set_user_language(user.id, 'en')
        await update.message.reply_text(t(user.id, 'lang_changed'), reply_markup=get_main_keyboard(user.id))
    elif text == "🔙 Back":
        await update.message.reply_text(t(user.id, 'help'), reply_markup=get_main_keyboard(user.id), parse_mode='Markdown')
    else:
        await update.message.reply_text(t(user.id, 'lang_select'), reply_markup=get_language_keyboard())

async def handle_game_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    text = update.message.text.strip()
    
    # Проверяем кнопки
    button_texts = [
        t(user.id, 'button_send'), t(user.id, 'button_stats'), 
        t(user.id, 'button_export'), t(user.id, 'button_table'),
        t(user.id, 'button_lang'), t(user.id, 'button_help'),
        "🇷🇺 Русский", "🇬🇧 English", "🔙 Back"
    ]
    if text in button_texts:
        return
    
    parts = text.split()
    if len(parts) < 3:
        await update.message.reply_text(
            t(user.id, 'error_format'),
            reply_markup=get_main_keyboard(user.id),
            parse_mode='Markdown'
        )
        return
    
    try:
        game_nickname = parts[0]
        number1 = float(parts[1].replace(',', '.'))
        number2 = float(parts[2].replace(',', '.'))
        
        if number1 >= number2:
            await update.message.reply_text(
                t(user.id, 'error_validation', num1=number1, num2=number2),
                reply_markup=get_main_keyboard(user.id),
                parse_mode='Markdown'
            )
            return
        
        success = save_to_google_sheets(user, game_nickname, number1, number2)
        
        if user.id not in user_data_storage:
            user_data_storage[user.id] = []
        
        record = {
            'username': user.username or user.first_name,
            'game_nickname': game_nickname,
            'number1': number1,
            'number2': number2,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        user_data_storage[user.id].append(record)
        
        num1_str = f"{number1:g}".replace('.', ',')
        num2_str = f"{number2:g}".replace('.', ',')
        records_count = len(user_data_storage[user.id])
        
        if success:
            if user.id == ADMIN_ID:
                response = t(user.id, 'saved_admin', nick=game_nickname, num1=num1_str, num2=num2_str, count=records_count)
            elif user.id in VIP_USERS:
                response = t(user.id, 'saved_vip', nick=game_nickname, num1=num1_str, num2=num2_str, count=records_count)
            else:
                response = t(user.id, 'saved_normal', nick=game_nickname, num1=num1_str, num2=num2_str, count=records_count)
            
            await update.message.reply_text(
                response,
                reply_markup=get_main_keyboard(user.id),
                parse_mode='Markdown'
            )
        else:
            error_response = f"⚠️ {t(user.id, 'saved_normal', nick=game_nickname, num1=num1_str, num2=num2_str, count=records_count)}\n\n⚠️ Data received but not saved to table"
            await update.message.reply_text(error_response, reply_markup=get_main_keyboard(user.id))
        
    except ValueError:
        await update.message.reply_text(
            t(user.id, 'error_numbers'),
            reply_markup=get_main_keyboard(user.id),
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text(
            f"❌ Error: {str(e)}",
            reply_markup=get_main_keyboard(user.id)
        )

async def my_data_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    
    if user.id not in user_data_storage or not user_data_storage[user.id]:
        await update.message.reply_text(
            t(user.id, 'no_data'),
            reply_markup=get_main_keyboard(user.id)
        )
        return
    
    records = user_data_storage[user.id]
    records_text = ""
    
    for i, record in enumerate(records[-5:], 1):
        num1_str = f"{record['number1']:g}".replace('.', ',')
        num2_str = f"{record['number2']:g}".replace('.', ',')
        records_text += f"{i}. {record['game_nickname']} | {num1_str} | {num2_str} | {record['timestamp'][:16]}\n"
    
    if len(records) > 5:
        records_text += f"\n... and {len(records) - 5} more"
    
    await update.message.reply_text(
        t(user.id, 'stats', count=len(records), records=records_text, url=SPREADSHEET_URL),
        reply_markup=get_main_keyboard(user.id)
    )

async def export_excel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    
    if user.id not in user_data_storage or not user_data_storage[user.id]:
        await update.message.reply_text(
            t(user.id, 'export_no_data'),
            reply_markup=get_main_keyboard(user.id)
        )
        return
    
    df = pd.DataFrame(user_data_storage[user.id])
    excel_buffer = io.BytesIO()
    
    with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
        df.to_excel(writer, sheet_name='Game Data', index=False)
    
    excel_buffer.seek(0)
    
    await update.message.reply_document(
        document=excel_buffer,
        filename=f'game_data_{user.id}.xlsx',
        caption=t(user.id, 'export_success')
    )

async def open_sheet_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    await update.message.reply_text(
        t(user.id, 'table_info', url=SPREADSHEET_URL),
        reply_markup=get_main_keyboard(user.id)
    )

def main():
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Обработчики команд
    application.add_handler(CommandHandler("start", start))
    
    # Обработчики кнопок
    application.add_handler(MessageHandler(filters.Text([LANGUAGES['ru']['button_send'], LANGUAGES['en']['button_send']]), send_data_handler))
    application.add_handler(MessageHandler(filters.Text([LANGUAGES['ru']['button_stats'], LANGUAGES['en']['button_stats']]), my_data_handler))
    application.add_handler(MessageHandler(filters.Text([LANGUAGES['ru']['button_export'], LANGUAGES['en']['button_export']]), export_excel_handler))
    application.add_handler(MessageHandler(filters.Text([LANGUAGES['ru']['button_table'], LANGUAGES['en']['button_table']]), open_sheet_handler))
    application.add_handler(MessageHandler(filters.Text([LANGUAGES['ru']['button_help'], LANGUAGES['en']['button_help']]), help_handler))
    application.add_handler(MessageHandler(filters.Text([LANGUAGES['ru']['button_lang'], LANGUAGES['en']['button_lang'], "🇷🇺 Русский", "🇬🇧 English", "🔙 Back"]), language_handler))
    
    # Обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_game_data))
    
    print("🤖 Bot started!")
    if sheet:
        print("✅ Auto-save to Google Sheets ENABLED")
    else:
        print("❌ Auto-save DISABLED")
    print(f"📊 Table: {SPREADSHEET_URL}")
    print("🌐 Multi-language support: Русский, English")
    
    application.run_polling()

if __name__ == "__main__":
    main()
