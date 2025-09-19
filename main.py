from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ChatMemberHandler, MessageHandler, filters, ContextTypes
import requests

BOT_TOKEN = '8171187677:AAFl3IPc80oPQtLpPdJW8k7RKSPqDzyGfdM'
VPNAPI_KEY = 'acaed430f7624470b7ffa37800e6002c'

EU_GROUP_LINKS = {
    'DE': 'https://t.me/+iiD6bFqN65tjZTM1',
    'FR': 'https://t.me/+rXpLbT8eyJ03ZjY1',
    'IT': 'https://t.me/+jx4hS8dy5LxjNzA1',
    'ES': 'https://t.me/+UT0fKUqYgwExZjg1',
    'NL': 'https://t.me/+OdaRppMceI45ZjJl',
    'SE': 'https://t.me/+quqpvyOPee85NjJl',
    'NO': 'https://t.me/+VncsFlNLDZdlNWM1',
    'DK': 'https://t.me/+vSL52my0xN45N2Zl',
    'FI': 'https://t.me/+MHT1VVJ-cc1jMWI9',
    'AT': 'https://t.me/+H9YeLIWVq2k0M2Y9'
}

EUROPE_CODES = set(EU_GROUP_LINKS.keys())

WELCOME_MESSAGE = '''👋 Selamat datang, {mention}!
Selamat bergabung di Grup Dating Eropa ❤️🇪🇺
Gunakan perintah berikut:
👉 /rules - Lihat aturan grup
👉 /verify - Verifikasi lokasi Anda
👉 /join - Gabung grup sesuai negara
'''

RULES_MESSAGE = '''📜 Aturan Grup Dating Eropa:
1. Grup ini hanya untuk warga negara Eropa 🇪🇺
2. Tidak boleh spam, iklan, atau posting link luar
3. Hormati sesama anggota
4. Dilarang menyebar konten vulgar
5. Pelanggaran akan diblokir tanpa peringatan
'''

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    mention = user.mention_html()
    await update.message.reply_html(WELCOME_MESSAGE.format(mention=mention))

async def rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(RULES_MESSAGE)

async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Untuk bergabung ke grup sesuai negara Anda, silakan gunakan perintah /verify terlebih dahulu.")

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ip_req = requests.get("https://api64.ipify.org?format=json")
    ip = ip_req.json().get("ip")

    api_url = f"https://vpnapi.io/api/{ip}?key={VPNAPI_KEY}"
    response = requests.get(api_url)
    data = response.json()

    country = data.get("location", {}).get("country_code")
    flag = chr(127397 + ord(country[0])) + chr(127397 + ord(country[1])) if country else ""

    if country in EUROPE_CODES:
        link = EU_GROUP_LINKS[country]
        await update.message.reply_text(f"✅ Negara terdeteksi: {flag} {country}\nSilakan gabung grup ini: {link}")
    else:
        await update.message.reply_text(f"❌ Maaf, layanan ini hanya untuk negara-negara Eropa 🇪🇺\nNegara kamu terdeteksi: {flag} {country}")

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.chat_member.new_chat_members:
        mention = member.mention_html()
        await context.bot.send_message(
            chat_id=update.chat_member.chat.id,
            text=WELCOME_MESSAGE.format(mention=mention),
            parse_mode='HTML'
        )

async def delete_spam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if any(word in update.message.text.lower() for word in ["http", "t.me", "porn", "xxx"]):
        await update.message.delete()

if name == 'main':
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("rules", rules))
    app.add_handler(CommandHandler("join", join))
    app.add_handler(CommandHandler("verify", verify))
    app.add_handler(ChatMemberHandler(welcome_new_member, ChatMemberHandler.CHAT_MEMBER))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, delete_spam))

    app.run_polling()
