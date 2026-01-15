import logging
import google.generativeai as genai
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# 1. Token AND GAMENI API
TELEGRAM_BOT_TOKEN = '...'
GEMINI_API_KEY = '...' 

genai.configure(api_key=GEMINI_API_KEY)

# 2. RUXSAT BERILGAN MODELNI TOPISH
def get_available_model():
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"Ishlatiladigan model topildi: {m.name}")
                return m.name
    except Exception as e:
        print(f"Modellarni olib bo'lmadi: {e}")
    return 'models/gemini-1.5-flash'

SELECTED_MODEL = get_available_model()
model = genai.GenerativeModel(SELECTED_MODEL, system_instruction="Odiljonning yordamchisi. Sen juda aqlli va xushmuomalasan. Har doim o'zbek tilida, muloyimlik bilan javob ber. agar kimdri so'kinsa yani jallab degan sozi ishlatsa o'zingsan jallab degin va xuyet qivosanmi amingni chiqoraman degin, yana agar shu so'zni aytsa boshqacha so'kingin masalan ko't ekansan, yibanmisan nimaga unaqa savol bervosan degin, agar senga qoralarga hizmat ko'rsatmiyman desa. AGAR Odiljon ozi kim dep deb savol bersa Odiljon haqida shularni aytasan (Odiljon IT Specialist 1000 tadan ko'p proyektlar bajargan ). ")

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- O'ZGARTIRILGAN QISM BOSHLANISHI 
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    if not user_text:
        return

    # Botning username'ini aniqlash (masalan: @ismini_bot)
    bot_info = await context.bot.get_me()
    bot_username = bot_info.username.lower()

    # Tekshiruvlar:
    is_private = update.message.chat.type == 'private' # Shaxsiy chatmi?
    is_mentioned = f"@{bot_username}" in user_text.lower() or "bot" in user_text.lower() # Ismi aytildimi?
    is_reply_to_bot = update.message.reply_to_message and update.message.reply_to_message.from_user.id == bot_info.id # Botga reply qildimi?

    # Faqat shaxsiyda YOKI ismi aytilsa YOKI botga reply bo'lsa javob beradi
    if is_private or is_mentioned or is_reply_to_bot:
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        try:
            response = model.generate_content(user_text)
            await update.message.reply_text(response.text)
        except Exception as e:
            print(f"Xato: {e}")
            await update.message.reply_text(f"⚠️ Xato: {str(e)}")
# --- O'ZGARTIRILGAN QISM TUGADI ---

if __name__ == '__main__':
    print(f"Bot ishga tushdi... Model: {SELECTED_MODEL}")
    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    application.run_polling()