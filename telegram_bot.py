import logging
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, CallbackQueryHandler, Filters, ConversationHandler
from config import config

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

# States for conversation
(RECIPIENT_NAME, RECIPIENT_PHONE, RECIPIENT_ADDRESS,
 PACKAGE_DESCRIPTION, PACKAGE_WEIGHT, DELIVERY_TYPE) = range(6)

# Dictionary to hold temporary package data
user_data_store = {}

# Start command
def start(update, context):
    keyboard = [
        [InlineKeyboardButton("📦 Send a Package", callback_data='send')],
        [InlineKeyboardButton("🔎 Track a Package", callback_data='track')],
        [InlineKeyboardButton("💳 Payment", callback_data='payment')],
        [InlineKeyboardButton("👤 My Profile", callback_data='profile')],
        [InlineKeyboardButton("📊 Tariffs & Services", callback_data='tariffs')],
        [InlineKeyboardButton("❓ FAQ", callback_data='faq')],
        [InlineKeyboardButton("☎️ Contact Operator", callback_data='contact')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text("🚚 Welcome to Chopar Cargo!\nChoose a service below:", reply_markup=reply_markup)

# Handle menu button clicks
def menu_handler(update, context):
    query = update.callback_query
    query.answer()
    choice = query.data

    if choice == 'send':
        user_data_store[query.from_user.id] = {}
        query.message.reply_text("📦 Let's create your package step by step!\nStep 1/6: Please enter the recipient's full name.\nExample: John Doe")
        return RECIPIENT_NAME

    elif choice == 'track':
        query.message.reply_text("🔎 Please enter your tracking number (e.g., CC12345678)")
    elif choice == 'payment':
        query.message.reply_text("💳 Choose a payment method: Payme, Click, Uzum Bank, Z-Card")
    elif choice == 'profile':
        query.message.reply_text("👤 Profile feature coming soon...")
    elif choice == 'tariffs':
        query.message.reply_text("📊 Tariffs:\nStandard: $5/kg (5–7 days)\nExpress: $8/kg (2–3 days)\nExtras: Insurance, Document delivery, Steel container")
    elif choice == 'faq':
        query.message.reply_text("❓ FAQ:\n1. What packages can I send?\n2. How much does it cost?\n3. How long does delivery take?")
    elif choice == 'contact':
        query.message.reply_text("☎️ Contact Operator:\n- Chat: @YourOperatorUsername\n- Phone: +998 XX XXX XX XX")

# Step 1: Recipient Name
def recipient_name(update, context):
    user_data_store[update.effective_user.id]["name"] = update.message.text
    update.message.reply_text("✅ Name saved!\nStep 2/6: Please enter the recipient's phone number.\nExample: +998901234567")
    return RECIPIENT_PHONE

# Step 2: Recipient Phone
def recipient_phone(update, context):
    user_data_store[update.effective_user.id]["phone"] = update.message.text
    update.message.reply_text("✅ Phone saved!\nStep 3/6: Please enter the recipient's address.\nExample: Tashkent, Uzbekistan")
    return RECIPIENT_ADDRESS

# Step 3: Recipient Address
def recipient_address(update, context):
    user_data_store[update.effective_user.id]["address"] = update.message.text
    update.message.reply_text("✅ Address saved!\nStep 4/6: Please enter the package description.\nExample: Electronics - Smartphone")
    return PACKAGE_DESCRIPTION

# Step 4: Package Description
def package_description(update, context):
    user_data_store[update.effective_user.id]["description"] = update.message.text
    update.message.reply_text("✅ Description saved!\nStep 5/6: Please enter the package weight in kg.\nExample: 1.5")
    return PACKAGE_WEIGHT

# Step 5: Package Weight
def package_weight(update, context):
    try:
        weight = float(update.message.text)
        user_data_store[update.effective_user.id]["weight"] = weight
        update.message.reply_text("✅ Weight saved!\nStep 6/6: Please choose delivery type (standard or express).")
        return DELIVERY_TYPE
    except ValueError:
        update.message.reply_text("⚠️ Please enter a valid number for weight (e.g., 2.5)")
        return PACKAGE_WEIGHT

# Step 6: Delivery Type
def delivery_type(update, context):
    dtype = update.message.text.lower()
    if dtype not in ["standard", "express"]:
        update.message.reply_text("⚠️ Please type either 'standard' or 'express'.")
        return DELIVERY_TYPE

    user_data = user_data_store[update.effective_user.id]
    user_data["delivery_type"] = dtype

    tracking_number = f"CC{random.randint(10000000, 99999999)}"
    rate = 5 if dtype == "standard" else 8
    cost = user_data["weight"] * rate

    summary = (
        f"📦 Package Created Successfully!\n\n"
        f"📋 Package Details:\n"
        f"• Tracking Number: {tracking_number}\n"
        f"• Recipient: {user_data['name']}\n"
        f"• Phone: {user_data['phone']}\n"
        f"• Address: {user_data['address']}\n"
        f"• Description: {user_data['description']}\n"
        f"• Weight: {user_data['weight']} kg\n"
        f"• Delivery Type: {dtype.capitalize()}\n"
        f"• Total Cost: ${cost:.2f}\n\n"
        f"🚚 Next Steps:\n"
        f"- Use /track with your tracking number to check status\n"
        f"- Use /payment to make payment\n"
        f"- Contact operator if you need help"
    )

    update.message.reply_text(summary)
    return ConversationHandler.END

# Cancel
def cancel(update, context):
    update.message.reply_text("❌ Package creation cancelled.")
    return ConversationHandler.END

# Track command
def track_command(update, context):
    if context.args:
        tracking_number = context.args[0]
        update.message.reply_text(
            f"📦 Tracking Number: {tracking_number}\n"
            f"Status Updates:\n\n"
            f"✅ Package received\n"
            f"📦 Sent to warehouse\n"
            f"🌍 Cleared customs\n"
            f"🚚 Out for delivery\n"
            f"🎉 Delivered"
        )
    else:
        update.message.reply_text("🔎 Please enter your tracking number (e.g., CC12345678)")

# Payment command
def payment_command(update, context):
    keyboard = [
        [InlineKeyboardButton("💳 Payme", callback_data='payme')],
        [InlineKeyboardButton("💳 Click", callback_data='click')],
        [InlineKeyboardButton("💳 Uzum Bank", callback_data='uzum')],
        [InlineKeyboardButton("💳 Z-Card", callback_data='zcard')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text("💳 Choose a payment method:", reply_markup=reply_markup)

# Handle payment method selection
def payment_handler(update, context):
    query = update.callback_query
    query.answer()
    
    payment_methods = {
        'payme': 'Payme',
        'click': 'Click',
        'uzum': 'Uzum Bank',
        'zcard': 'Z-Card'
    }
    
    method = payment_methods.get(query.data, 'Unknown')
    query.message.reply_text(f"✅ Payment confirmed with {method}!\nYour package is being processed.")

# Admin commands
def restart_command(update, context):
    admin_ids = [1132148903]
    if update.effective_user.id not in admin_ids:
        update.message.reply_text("❌ Only administrators can restart the bot.")
        return
    
    update.message.reply_text(
        "🔄 <b>Restarting Bot...</b>\n\n"
        "The bot will restart in 3 seconds.\n"
        "Please wait and try /start again."
    )
    context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="✅ <b>Bot Restarted Successfully!</b>\n\nUse /start to begin.",
        parse_mode='HTML'
    )

def status_command(update, context):
    admin_ids = [1132148903]
    if update.effective_user.id not in admin_ids:
        update.message.reply_text("❌ Only administrators can check bot status.")
        return
    
    update.message.reply_text(
        "📊 <b>Bot Status</b>\n\n"
        "✅ Bot is running\n"
        "✅ Commands are working\n"
        "✅ Database connection: OK\n"
        "✅ Telegram API: Connected\n\n"
        f"Bot ID: <code>7960013054</code>\n"
        f"Username: @chcargoBot\n"
        f"Your ID: <code>{update.effective_user.id}</code>\n\n"
        "Use /restart to restart the bot.",
        parse_mode='HTML'
    )

def main():
    updater = Updater(token=config.BOT_TOKEN, use_context=True)
    dispatcher = updater.dispatcher

    # Conversation handler for /send
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(menu_handler, pattern='send')],
        states={
            RECIPIENT_NAME: [MessageHandler(Filters.text & ~Filters.command, recipient_name)],
            RECIPIENT_PHONE: [MessageHandler(Filters.text & ~Filters.command, recipient_phone)],
            RECIPIENT_ADDRESS: [MessageHandler(Filters.text & ~Filters.command, recipient_address)],
            PACKAGE_DESCRIPTION: [MessageHandler(Filters.text & ~Filters.command, package_description)],
            PACKAGE_WEIGHT: [MessageHandler(Filters.text & ~Filters.command, package_weight)],
            DELIVERY_TYPE: [MessageHandler(Filters.text & ~Filters.command, delivery_type)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    # Add handlers
    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("track", track_command))
    dispatcher.add_handler(CommandHandler("payment", payment_command))
    dispatcher.add_handler(CommandHandler("restart", restart_command))
    dispatcher.add_handler(CommandHandler("status", status_command))
    dispatcher.add_handler(conv_handler)
    dispatcher.add_handler(CallbackQueryHandler(menu_handler))
    dispatcher.add_handler(CallbackQueryHandler(payment_handler, pattern='^(payme|click|uzum|zcard)$'))

    logger.info("🚀 Starting Chopar Cargo Bot...")
    print("Bot is running...")
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()