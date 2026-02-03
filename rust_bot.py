import asyncio
import json
import websockets
import requests
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

# --- КОНФИГУРАЦИЯ ---
# Замени TOKEN на свой. ADMIN_IDS — это список ID (твой и друга)
TOKEN = "8547134362:AAHkENlUNM3MBYJwqFNCv0-CoEXbl_2ONEM"
ADMIN_IDS = [8019907955, 8391682882] 

# Данные Pterodactyl API (Alkad)
PTERO_URL = "https://panel.alkad.org"
PTERO_KEY = "ptlc_6tJZgUeoKY5oCjnMS9XPv68brBud8GMvfVvw9BLbEgt"
SERVER_ID = "5fa1a3c8"

# Данные RCON
RCON_IP = "62.122.214.110"
RCON_PORT = "20602"
RCON_PASS = "SmeniParol_V6D21yPh3"

# Кнопки
REPLY_KEYBOARD = [
    ["📊 Статус", "🔄 Рестарт 60с"],
    ["🔌 Тест плагинов", "📁 Статус сервера (status)"],
    ["▶️ Старт", "🛑 Стоп", "♻️ Рестарт (Панель)"]
]
MARKUP = ReplyKeyboardMarkup(REPLY_KEYBOARD, resize_keyboard=True)

# --- МИНИ-ВЕБ-СЕРВЕР (Чтобы Koyeb не отключал бота) ---
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot is online and healthy!")

def run_health_check():
    server = HTTPServer(('0.0.0.0', 8080), HealthCheckHandler)
    server.serve_forever()

# --- ФУНКЦИИ API (Питание) ---
def ptero_control(signal):
    url = f"{PTERO_URL}/api/client/servers/{SERVER_ID}/power"
    headers = {
        "Authorization": f"Bearer {PTERO_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    try:
        res = requests.post(url, json={"signal": signal}, headers=headers)
        return res.status_code == 204
    except:
        return False

# --- ФУНКЦИЯ RCON ---
async def send_rcon(command):
    password = RCON_PASS.strip()
    uris = [f"ws://{RCON_IP}:{RCON_PORT}/{password}", f"wss://{RCON_IP}:{RCON_PORT}/{password}"]
    for uri in uris:
        try:
            async with websockets.connect(uri, close_timeout=5) as websocket:
                await websocket.send(json.dumps({"Identifier": 1, "Message": command, "Name": "WebRcon"}))
                return await asyncio.wait_for(websocket.recv(), timeout=5.0)
        except: continue
    return None

# --- ОБРАБОТЧИК ПЛАГИНОВ (.cs файлы) ---
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    doc = update.message.document
    if doc.file_name.endswith(".cs"):
        status_msg = await update.message.reply_text(f"⏳ Загружаю `{doc.file_name}` на сервер...")
        file = await doc.get_file()
        f_bytes = await file.download_as_bytearray()
        

        url = f"{PTERO_URL}/api/client/servers/{SERVER_ID}/files/write?file=%2Foxide
