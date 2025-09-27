"""
Basic handlers for Chopar Cargo Bot
"""
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.database import db
from keyboards import get_main_menu, get_back_to_menu_keyboard
from config import config

router = Router()

@router.message(CommandStart())
async def start_command(message: Message, state: FSMContext):
    """Handle /start command"""
    await state.clear()
    
    # Get or create user
    user = await db.get_user_by_telegram_id(message.from_user.id)
    if not user:
        user = await db.create_user(
            telegram_id=message.from_user.id,
            name=message.from_user.full_name
        )
    
    welcome_text = f"""
🚚 Welcome to Chopar Cargo! 🚚

Hello {user.name or message.from_user.first_name}! 

We provide reliable and fast courier services. 
Choose an option from the menu below:

📦 Send packages anywhere
🔎 Track your shipments  
💰 View our competitive tariffs
👤 Manage your profile
💳 Make payments securely
❓ Get answers to common questions
📞 Contact our operators

Let's get started! 🚀
"""
    
    await message.answer(welcome_text, reply_markup=get_main_menu())

@router.message(F.text == "🔙 Main Menu")
async def back_to_main_menu(message: Message, state: FSMContext):
    """Return to main menu"""
    await state.clear()
    await message.answer("🏠 Main Menu", reply_markup=get_main_menu())

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu_callback(callback: CallbackQuery, state: FSMContext):
    """Handle back to menu callback"""
    await state.clear()
    await callback.message.edit_text("🏠 Main Menu")
    await callback.message.answer("Choose an option:", reply_markup=get_main_menu())
    await callback.answer()

@router.message(F.text == "💰 Tariffs")
async def show_tariffs(message: Message):
    """Show tariff information"""
    tariffs_text = f"""
💰 **Chopar Cargo Tariffs**

📦 **Standard Delivery**
• ${config.TARIFFS['standard']:.2f} per kg
• Delivery: 5-7 business days
• Basic tracking included

⚡ **Express Delivery**  
• ${config.TARIFFS['express']:.2f} per kg
• Delivery: 2-3 business days
• Priority handling & tracking

🛡️ **Additional Services**
• Extra Insurance: ${config.TARIFFS['extra_insurance']:.2f} per kg
• Professional Packaging: ${config.TARIFFS['packaging']:.2f} per package

🎁 **Bonus System**
• Get 10% discount after {config.PACKAGES_FOR_BONUS} shipments!
• Bonus points never expire

💳 **Payment Methods**
• Payme, Click (online)
• Cash on delivery
• Bank transfer

📞 Need a custom quote? Contact our operator!
"""
    
    await message.answer(tariffs_text, parse_mode="Markdown", reply_markup=get_back_to_menu_keyboard())

@router.message(F.text == "❓ FAQ")
async def show_faq(message: Message):
    """Show frequently asked questions"""
    faq_text = """
❓ **Frequently Asked Questions**

**Q: How long does delivery take?**
A: Standard: 5-7 days, Express: 2-3 days

**Q: How can I track my package?**
A: Use your tracking number in "🔎 Track package" menu

**Q: What items can't be shipped?**
A: Prohibited items include hazardous materials, liquids, fragile electronics without proper packaging

**Q: Is insurance included?**
A: Basic coverage up to $100 is included. Extra insurance available

**Q: Can I change delivery address?**
A: Yes, contact operator before package reaches destination country

**Q: What if my package is damaged?**
A: Report within 24 hours of delivery. We'll investigate and compensate if fault is ours

**Q: How do I get bonus discounts?**
A: Send 5 packages and get 10% discount on your next shipment!

**Q: What payment methods do you accept?**
A: Payme, Click, cash on delivery, bank transfer

📞 Still have questions? Contact our operator!
"""
    
    await message.answer(faq_text, parse_mode="Markdown", reply_markup=get_back_to_menu_keyboard())

@router.message(F.text == "📞 Contact operator")
async def contact_operator(message: Message):
    """Show operator contact information"""
    contact_text = f"""
📞 **Contact Our Operator**

🏢 **Chopar Cargo Support**

📱 Phone: {config.OPERATOR_PHONE}
💬 Telegram: {config.OPERATOR_USERNAME}

⏰ **Working Hours:**
Monday - Friday: 9:00 - 18:00
Saturday: 9:00 - 15:00
Sunday: Closed

🌐 **Languages:**
• Uzbek 🇺🇿
• Russian 🇷🇺  
• English 🇺🇸

Our operators are ready to help you with:
• Custom shipping solutions
• Package status updates
• Payment assistance
• Special delivery requirements
• Complaints and suggestions

Don't hesitate to reach out! 😊
"""
    
    await message.answer(contact_text, parse_mode="Markdown", reply_markup=get_back_to_menu_keyboard())



