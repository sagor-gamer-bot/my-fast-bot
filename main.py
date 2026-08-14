import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from flask import Flask
import threading
import os

# ----------------- এখানে আপনার তথ্যগুলো দিন -----------------
BOT_TOKEN = "8653301787:AAEJaX_zJ-qmrq4L1aGpo6zUD66dBFsp2eE"
CHANNEL_USERNAME = "@your_sagor_o"  # আপনার চ্যানেলের ইউজারনেম (@ সহ)
WEB_APP_URL = "https://kaleidoscopic-syrniki-281c26.netlify.app/"  # আপনার ওয়েবসাইটের লিঙ্ক
# -------------------------------------------------------------

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# বটকে সজাগ ও ফাস্ট রাখার জন্য ওয়েব সার্ভার
@app.route('/')
def home():
    return "Bot is completely alive and running fast!"

def run_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

# ইউজার চ্যানেলে জয়েন আছে কি না যাচাই করার ফাংশন
def is_user_joined(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['creator', 'administrator', 'member']:
            return True
        return False
    except Exception:
        return False

# /start কমান্ড দিলে যা হবে
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    if is_user_joined(user_id):
        send_miniapp_button(message.chat.id)
    else:
        send_verification_buttons(message.chat.id)

# চ্যানেল জয়েন ও ভেরিফাই বাটন
def send_verification_buttons(chat_id):
    markup = InlineKeyboardMarkup()
    # চ্যানেলের লিঙ্ক তৈরি
    channel_link = f"https://t.me/{CHANNEL_USERNAME[1:]}"
    join_btn = InlineKeyboardButton("📢 চ্যানেলে জয়েন করুন", url=channel_link)
    verify_btn = InlineKeyboardButton("✅ ভেরিফাই করুন", callback_data="check_verify")
    
    markup.add(join_btn)
    markup.add(verify_btn)
    
    text = "👋 **স্বাগতম!**\n\nMini App ব্যবহার করতে হলে প্রথমে আমাদের চ্যানেলে জয়েন করুন।\n\n১. **'চ্যানেলে জয়েন করুন'** বাটনে ক্লিক করুন।\n২. জয়েন হওয়ার পর ফিরে এসে **'ভেরিফাই করুন'** বাটনে ক্লিক করুন।"
    bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=markup)

# Mini App ওপেন করার বাটন
def send_miniapp_button(chat_id):
    markup = InlineKeyboardMarkup()
    webapp_btn = InlineKeyboardButton("🚀 Mini App ওপেন করুন", web_app=WebAppInfo(url=WEB_APP_URL))
    markup.add(webapp_btn)
    
    text = "🎉 **ভেরিফিকেশন সফল!**\n\nনিচের বাটনে ক্লিক করে কাজ শুরু করুন:"
    bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=markup)

# ভেরিফাই বাটনে ক্লিক করলে যা হবে
@bot.callback_query_handler(func=lambda call: call.data == "check_verify")
def verify_callback(call):
    user_id = call.from_user.id
    if is_user_joined(user_id):
        bot.answer_callback_query(call.id, "✅ ভেরিফিকেশন সফল হয়েছে!")
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except:
            pass
        send_miniapp_button(call.message.chat.id)
    else:
        bot.answer_callback_query(call.id, "❌ আপনি এখনো চ্যানেলে জয়েন করেননি! আগে জয়েন করুন।", show_alert=True)

if __name__ == "__main__":
    # ওয়েব সার্ভার চালু করা (যাতে বট না ঘুমায়)
    server_thread = threading.Thread(target=run_server)
    server_thread.start()
    
    # বট চালু করা
    print("Bot is running perfectly...")
    bot.infinity_polling()
