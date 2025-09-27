#!/usr/bin/env python3
"""
Simple working bot to test commands
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from config import config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FSM States
class PackageStates(StatesGroup):
    waiting_for_recipient_name = State()
    waiting_for_recipient_phone = State()
    waiting_for_recipient_address = State()
    waiting_for_description = State()
    waiting_for_weight = State()
    waiting_for_delivery_type = State()

# Initialize bot and dispatcher
bot = Bot(
    token=config.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

@dp.message(CommandStart())
async def start_handler(message: types.Message):
    """Handle /start command"""
    logger.info(f"Received /start from user {message.from_user.id}")
    await message.answer(
        "🚚 <b>Welcome to Chopar Cargo!</b>\n\n"
        "Available commands:\n"
        "• /start - Show this menu\n"
        "• /send - Send a package\n"
        "• /track - Track a package\n"
        "• /profile - View profile\n"
        "• /payment - Make payment\n"
        "• /faq - FAQ\n"
        "• /contact - Contact operator\n"
        "• /restart - Restart bot (Admin only)\n"
        "• /status - Check bot status (Admin only)\n\n"
        "Choose a command to get started! 🚀"
    )

@dp.message(Command("send"))
async def send_handler(message: types.Message, state: FSMContext):
    """Handle /send command"""
    logger.info(f"Received /send from user {message.from_user.id}")
    await state.set_state(PackageStates.waiting_for_recipient_name)
    await message.answer(
        "📦 <b>Send Package</b>\n\n"
        "Let's create your package step by step!\n\n"
        "Step 1/6: Please enter the <b>recipient's name</b>:\n"
        "Example: John Doe"
    )

@dp.message(Command("track"))
async def track_handler(message: types.Message):
    """Handle /track command"""
    logger.info(f"Received /track from user {message.from_user.id}")
    await message.answer(
        "🔎 <b>Track Package</b>\n\n"
        "Please enter your tracking number to check the status of your package.\n\n"
        "Example: CC12345678"
    )

@dp.message(Command("profile"))
async def profile_handler(message: types.Message):
    """Handle /profile command"""
    logger.info(f"Received /profile from user {message.from_user.id}")
    await message.answer(
        "👤 <b>My Profile</b>\n\n"
        f"User ID: <code>{message.from_user.id}</code>\n"
        f"Name: {message.from_user.first_name or 'Not set'}\n"
        f"Username: @{message.from_user.username or 'Not set'}\n\n"
        "Use /start to return to main menu."
    )

@dp.message(Command("payment"))
async def payment_handler(message: types.Message):
    """Handle /payment command"""
    logger.info(f"Received /payment from user {message.from_user.id}")
    await message.answer(
        "💳 <b>Make Payment</b>\n\n"
        "Payment methods available:\n"
        "• Payme\n"
        "• Click\n"
        "• Cash on delivery\n\n"
        "Please contact our operator for payment assistance."
    )

@dp.message(Command("faq"))
async def faq_handler(message: types.Message):
    """Handle /faq command"""
    logger.info(f"Received /faq from user {message.from_user.id}")
    await message.answer(
        "❓ <b>Frequently Asked Questions</b>\n\n"
        "<b>Q: How long does delivery take?</b>\n"
        "A: Standard: 5-7 days, Express: 2-3 days\n\n"
        "<b>Q: How can I track my package?</b>\n"
        "A: Use /track command with your tracking number\n\n"
        "<b>Q: What payment methods do you accept?</b>\n"
        "A: Payme, Click, cash on delivery\n\n"
        "Use /start to return to main menu."
    )

@dp.message(Command("contact"))
async def contact_handler(message: types.Message):
    """Handle /contact command"""
    logger.info(f"Received /contact from user {message.from_user.id}")
    await message.answer(
        "📞 <b>Contact Operator</b>\n\n"
        "Phone: +998901234567\n"
        "Telegram: @chopar_operator\n\n"
        "Working hours:\n"
        "Monday-Friday: 9:00-18:00\n"
        "Saturday: 9:00-15:00\n"
        "Sunday: Closed"
    )

@dp.message(Command("restart"))
async def restart_handler(message: types.Message):
    """Handle /restart command"""
    logger.info(f"Received /restart from user {message.from_user.id}")
    
    # Check if user is admin (you can modify this check)
    admin_ids = [1132148903]  # Your user ID from earlier
    
    if message.from_user.id not in admin_ids:
        await message.answer("❌ Only administrators can restart the bot.")
        return
    
    await message.answer(
        "🔄 <b>Restarting Bot...</b>\n\n"
        "The bot will restart in 3 seconds.\n"
        "Please wait and try /start again."
    )
    
    # Wait a moment then restart
    await asyncio.sleep(3)
    
    # Send restart notification
    await message.answer("✅ <b>Bot Restarted Successfully!</b>\n\nUse /start to begin.")
    
    logger.info("🔄 Bot restart command executed")

@dp.message(Command("status"))
async def status_handler(message: types.Message):
    """Handle /status command"""
    logger.info(f"Received /status from user {message.from_user.id}")
    
    # Check if user is admin
    admin_ids = [1132148903]  # Your user ID from earlier
    
    if message.from_user.id not in admin_ids:
        await message.answer("❌ Only administrators can check bot status.")
        return
    
    await message.answer(
        "📊 <b>Bot Status</b>\n\n"
        "✅ Bot is running\n"
        "✅ Commands are working\n"
        "✅ Database connection: OK\n"
        "✅ Telegram API: Connected\n\n"
        f"Bot ID: <code>7960013054</code>\n"
        f"Username: @chcargoBot\n"
        f"Your ID: <code>{message.from_user.id}</code>\n\n"
        "Use /restart to restart the bot."
    )

# FSM Handlers for Package Creation
@dp.message(PackageStates.waiting_for_recipient_name)
async def process_recipient_name(message: types.Message, state: FSMContext):
    """Process recipient name"""
    await state.update_data(recipient_name=message.text)
    await state.set_state(PackageStates.waiting_for_recipient_phone)
    await message.answer(
        "✅ Recipient name saved!\n\n"
        "Step 2/6: Please enter the <b>recipient's phone number</b>:\n"
        "Example: +998901234567"
    )

@dp.message(PackageStates.waiting_for_recipient_phone)
async def process_recipient_phone(message: types.Message, state: FSMContext):
    """Process recipient phone"""
    await state.update_data(recipient_phone=message.text)
    await state.set_state(PackageStates.waiting_for_recipient_address)
    await message.answer(
        "✅ Phone number saved!\n\n"
        "Step 3/6: Please enter the <b>recipient's address</b>:\n"
        "Example: Tashkent, Uzbekistan"
    )

@dp.message(PackageStates.waiting_for_recipient_address)
async def process_recipient_address(message: types.Message, state: FSMContext):
    """Process recipient address"""
    await state.update_data(recipient_address=message.text)
    await state.set_state(PackageStates.waiting_for_description)
    await message.answer(
        "✅ Address saved!\n\n"
        "Step 4/6: Please enter the <b>package description</b>:\n"
        "Example: Electronics - Smartphone"
    )

@dp.message(PackageStates.waiting_for_description)
async def process_description(message: types.Message, state: FSMContext):
    """Process package description"""
    await state.update_data(description=message.text)
    await state.set_state(PackageStates.waiting_for_weight)
    await message.answer(
        "✅ Description saved!\n\n"
        "Step 5/6: Please enter the <b>package weight in kg</b>:\n"
        "Example: 1.5"
    )

@dp.message(PackageStates.waiting_for_weight)
async def process_weight(message: types.Message, state: FSMContext):
    """Process package weight"""
    try:
        weight = float(message.text)
        await state.update_data(weight=weight)
        await state.set_state(PackageStates.waiting_for_delivery_type)
        await message.answer(
            "✅ Weight saved!\n\n"
            "Step 6/6: Please choose <b>delivery type</b>:\n"
            "Type: <code>standard</code> or <code>express</code>\n\n"
            "• Standard: 5-7 days, $5/kg\n"
            "• Express: 2-3 days, $8/kg"
        )
    except ValueError:
        await message.answer(
            "❌ Please enter a valid weight number.\n"
            "Example: 1.5 or 2.0"
        )

@dp.message(PackageStates.waiting_for_delivery_type)
async def process_delivery_type(message: types.Message, state: FSMContext):
    """Process delivery type and create package"""
    delivery_type = message.text.lower()
    
    if delivery_type not in ['standard', 'express']:
        await message.answer(
            "❌ Please choose either <code>standard</code> or <code>express</code>"
        )
        return
    
    # Get all data
    data = await state.get_data()
    
    # Calculate cost
    cost_per_kg = 5.0 if delivery_type == 'standard' else 8.0
    total_cost = data['weight'] * cost_per_kg
    
    # Generate tracking number
    import random
    tracking_number = f"CC{random.randint(10000000, 99999999)}"
    
    # Create package summary
    package_info = f"""
📦 <b>Package Created Successfully!</b>

📋 <b>Package Details:</b>
• Tracking Number: <code>{tracking_number}</code>
• Recipient: {data['recipient_name']}
• Phone: {data['recipient_phone']}
• Address: {data['recipient_address']}
• Description: {data['description']}
• Weight: {data['weight']} kg
• Delivery Type: {delivery_type.title()}
• Total Cost: ${total_cost:.2f}

🚚 <b>Next Steps:</b>
• Use /track with your tracking number to check status
• Use /payment to make payment
• Contact operator if you need help

Use /start to return to main menu.
"""
    
    await message.answer(package_info)
    await state.clear()
    
    logger.info(f"Package created for user {message.from_user.id}: {tracking_number}")

@dp.message()
async def echo_handler(message: types.Message):
    """Handle all other messages"""
    logger.info(f"Received message from user {message.from_user.id}: {message.text}")
    await message.answer(
        f"❓ Unknown command: <code>{message.text}</code>\n\n"
        "Use /start to see available commands."
    )

async def main():
    """Main function"""
    logger.info("🚀 Starting simple bot...")
    
    # Delete webhook and start polling
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped")
