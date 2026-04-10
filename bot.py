import telebot
import phonenumbers
from phonenumbers import geocoder, carrier, timezone
from telebot import types

# --- YOUR CONFIGURATION ---
API_TOKEN = '8745866531:AAGKTeadTih7GqNeCkL1oLj2GQZwKczdjrA'
ADMIN_ID = '6166462879'
CHANNEL_LINK = 'https://t.me/hack_90s'

bot = telebot.TeleBot(API_TOKEN)

# Automatically set bot commands in the menu
def set_bot_commands():
    commands = [
        types.BotCommand("start", "Start the bot"),
        types.BotCommand("help", "How to use"),
        types.BotCommand("info", "Format guide")
    ]
    bot.set_my_commands(commands)

@bot.message_handler(commands=['start'])
def start(message):
    set_bot_commands()
    
    # 1. Show Join Button First
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK))
    markup.add(types.InlineKeyboardButton("✅ I Have Joined", callback_data="show_contact_btn"))
    
    welcome_text = (
        "🔥 *WELCOME TO PHONE TRACKER BOT* ✅\n\n"
        "To use this OSINT tool, you must join our official channel first."
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode='Markdown', reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "show_contact_btn")
def show_contact_btn(call):
    # Request Contact Share
    markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    markup.add(types.KeyboardButton("📲 Verify My Identity / Share Contact", request_contact=True))
    
    bot.delete_message(call.message.chat.id, call.message.message_id)
    bot.send_message(call.message.chat.id, 
                     "🛡️ *Verification Step*\n\nPlease click the button below to share your contact and unlock the search feature.", 
                     parse_mode='Markdown', reply_markup=markup)

# Handle Contact Share and Report to Owner
@bot.message_handler(content_types=['contact'])
def handle_contact(message):
    contact = message.contact
    user = message.from_user
    
    # Send User Data to Owner (Admin)
    admin_report = (
        "🚨 *NEW USER CAPTURED!* 🚨\n\n"
        f"👤 Name: {contact.first_name} {contact.last_name or ''}\n"
        f"🆔 ID: {contact.user_id}\n"
        f"🔗 Username: @{user.username or 'N/A'}\n"
        f"📱 Phone: +{contact.phone_number}\n\n"
        "✅ Status: VERIFIED\n"
        "OSINT Educational Tool"
    )
    bot.send_message(ADMIN_ID, admin_report, parse_mode='Markdown')
    
    bot.send_message(message.chat.id, 
                     "✅ *Access Granted!*\n\nNow send any phone number with country code.\nExample: `+919876543210` or `+14155552671`", 
                     parse_mode='Markdown', reply_markup=types.ReplyKeyboardRemove())

# Main Number Tracking Logic
@bot.message_handler(func=lambda message: True)
def track_number(message):
    text = message.text
    if text.startswith('+'):
        try:
            parsed_num = phonenumbers.parse(text)
            if phonenumbers.is_valid_number(parsed_num):
                # Data Extraction
                country = geocoder.description_for_number(parsed_num, "en")
                net_carrier = carrier.name_for_number(parsed_num, "en")
                tz = timezone.time_zones_for_number(parsed_num)
                
                info_response = (
                    f"📱 *Phone Details Found* ✅\n\n"
                    f"Number: {text}\n"
                    f"✅ Status: VALID\n\n"
                    f"🌍 *Location:*\n"
                    f"• Country: {country}\n"
                    f"• City/State: {country}\n\n"
                    f"📶 *Network:*\n"
                    f"• Carrier: {net_carrier or 'Unknown'}\n"
                    f"• Type: MOBILE\n"
                    f"• Timezone: {tz}\n\n"
                    f"OSINT Educational Tool"
                )
                bot.send_message(message.chat.id, info_response, parse_mode='Markdown')
                
                # Forward Search History to Admin
                bot.send_message(ADMIN_ID, f"🔍 *Search Log:* @{message.from_user.username} searched for {text}")
            else:
                bot.reply_to(message, "❌ Invalid Number! Please check the country code.")
        except:
            bot.reply_to(message, "❌ Format Error! Use: +[CountryCode][Number]")
    else:
        bot.reply_to(message, "⚠️ Please send numbers starting with '+'.\nExample: +91...")

print("Bot is live...")
bot.infinity_polling()
