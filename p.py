from flask import Flask
from threading import Thread
import os

app = Flask('')

@app.route('/')
def home():
    return "Bot is Alive!"

def run():
    # Render otomatis menyediakan PORT lewat environment variable
    port = int(os.environ.get("PORT", 3000))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# Panggil fungsi ini sebelum bot polling
keep_alive()

# --- KODE BOT TELEGRAM KAMU DI SINI ---


import logging
import asyncio
import requests
from datetime import datetime
import pytz
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, CommandHandler, CallbackQueryHandler, filters, ContextTypes

logging.basicConfig(level=logging.ERROR)

# --- CONFIG & DATABASE (Edit di sini agar tidak capek) ---
TOKEN_TELEGRAM = "7682868285:AAEwN3NQ5R8Bqz5yXWYFfoFF7dQzFP2bZKY"
LINK_FOTO = "https://i.ibb.co.com/sJqPZ7Lr/4cbe4705ad95261f646461930aa912ff.jpg"

# Daftar Harga (Silakan edit sesukamu)
PRICE_LIST = {
    "Produk Premium A": "Rp 50.000",
    "Produk Premium B": "Rp 75.000",
    "Produk Premium C": "Rp 100.000",
    "Custom Service": "Hubungi Admin"
}

KATA_KASAR = ["anjing", "bangsat", "tolol", "goblok", "bego", "ajg", "bgst"]

NOTES = {
    "#rek": "💳 **Payment Details**\n\nE-Wallet: `adalah pokonya`\na/n Zumi Manager",
    "#testi": "⭐ **Testimonials**\n\nCheck our reputation: @TestiZumi",
    "#order": "🛒 **Order Format**\n\nName:\nProduct:\nQuantity:\nSend to @Zumi"
}

# --- ENGINE HAPUS OTOMATIS ---
async def self_destruct(message, delay=15):
    await asyncio.sleep(delay)
    try: await message.delete()
    except: pass

def get_time_data():
    tz = pytz.timezone('Asia/Jakarta')
    now = datetime.now(tz)
    jam = now.hour
    salam = "Good Morning" if 5 <= jam < 11 else "Good Afternoon" if 11 <= jam < 15 else "Good Evening" if 15 <= jam < 18 else "Good Night"
    return salam, now.strftime("%H:%M"), now.strftime("%A, %d %B")

# --- MENU UTAMA ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    salam, waktu, hari = get_time_data()
    
    caption = (
        f"*{salam}, {user.first_name}* — _{waktu}_\n"
        f"{hari}\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"Welcome to **ZumiStore Assistant**.\n"
        f"Ready to upgrade your experience?\n\n"
        f"✨ **Main Features**\n"
        f"• `/price`   Check our latest rates\n"
        f"• `/tiktok`  Download video (no wm)\n"
        f"• `/me`      Your account profile\n\n"
        f"🗨️ **Shortcuts**\n"
        f"Type `#rek` or `#order` for instant info.\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🛡️ _Self-destruction active: 15s_"
    )
    
    keyboard = [[InlineKeyboardButton("💳 MAKE A DONATION", url="https://t.me/Zumi")]]
    msg = await context.bot.send_photo(
        chat_id=update.effective_chat.id,
        photo=LINK_FOTO,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    asyncio.create_task(self_destruct(msg))

# --- FITUR NO. 3: PRICE LIST (/price) ---
async def price_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "💎 **OFFICIAL PRICE LIST**\n"
    text += "━━━━━━━━━━━━━━━━━━\n\n"
    
    for item, price in PRICE_LIST.items():
        text += f"• {item} — `{price}`\n"
    
    text += "\n━━━━━━━━━━━━━━━━━━\n"
    text += "_Interested? Use #order to start._"
    
    m = await update.message.reply_text(text, parse_mode='Markdown')
    asyncio.create_task(self_destruct(m))

# --- FITUR TIKTOK ---
async def tiktok_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return
    status = await update.message.reply_text("⏳ _Processing..._", parse_mode='Markdown')
    try:
        res = requests.get(f"https://www.tikwm.com/api/?url={context.args[0]}").json()
        if res.get("code") == 0:
            await context.bot.send_video(chat_id=update.effective_chat.id, video=res["data"]["play"], caption="✅ *Video Ready*")
            await status.delete()
        else:
            await status.edit_text("❌ *Link Invalid.*")
            asyncio.create_task(self_destruct(status))
    except:
        await status.edit_text("❌ *Error Connection.*")
        asyncio.create_task(self_destruct(status))

# --- PROFILE & MODERASI ---
async def info_me(update: Update, context: ContextTypes.DEFAULT_TYPE):
    m = await update.message.reply_text(f"👤 **Your Profile**\n\n• Name: {update.effective_user.first_name}\n• ID: `{update.effective_user.id}`", parse_mode='Markdown')
    asyncio.create_task(self_destruct(m))

async def moderasi_pesan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text: return
    text = update.message.text.lower()
    
    if text in NOTES:
        m = await update.message.reply_text(NOTES[text], parse_mode='Markdown')
        return asyncio.create_task(self_destruct(m))

    try:
        member = await context.bot.get_chat_member(update.effective_chat.id, update.effective_user.id)
        if member.status in ['creator', 'administrator']: return
    except: pass
    
    if ("t.me/" in text or "http" in text) and "tiktok.com" not in text: await update.message.delete()
    elif any(k in text for k in KATA_KASAR): await update.message.delete()

# --- RUN ---
if __name__ == '__main__':
    app = Application.builder().token(TOKEN_TELEGRAM).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("price", price_command))
    app.add_handler(CommandHandler("tiktok", tiktok_command))
    app.add_handler(CommandHandler("me", info_me))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), moderasi_pesan))
    app.add_handler(MessageHandler(filters.StatusUpdate.ALL, lambda u, c: u.message.delete()))
    
    print("✅ Online goblok!!!")
    app.run_polling()
