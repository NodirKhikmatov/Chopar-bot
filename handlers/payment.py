"""
Payment handlers for Chopar Cargo Bot
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import asyncio
import random

from database.database import db
from states import PaymentStates
from keyboards import get_main_menu, get_payment_methods, get_back_to_menu_keyboard

router = Router()

@router.message(F.text == "💳 Payment")
async def show_payment_menu(message: Message, state: FSMContext):
    """Show payment menu"""
    user = await db.get_user_by_telegram_id(message.from_user.id)
    
    # Get unpaid packages
    packages = await db.get_user_packages(user.id)
    unpaid_packages = [pkg for pkg in packages if pkg.status == "accepted"]
    
    if not unpaid_packages:
        await message.answer(
            "💳 **Payment Center**\n\n"
            "✅ You have no pending payments.\n\n"
            "All your packages are either paid or delivered.\n\n"
            "Send a new package to make a payment!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_keyboard()
        )
        return
    
    payment_text = "💳 **Payment Center**\n\n**Pending Payments:**\n\n"
    
    total_amount = 0
    for pkg in unpaid_packages:
        payment_text += f"""
📦 **{pkg.tracking_number}**
👤 To: {pkg.recipient_name}
💰 Amount: ${pkg.total_cost:.2f}
📅 Created: {pkg.created_at.strftime('%Y-%m-%d')}
---
"""
        total_amount += pkg.total_cost
    
    payment_text += f"\n💰 **Total Amount: ${total_amount:.2f}**\n\n"
    payment_text += "Choose your payment method:"
    
    await state.set_state(PaymentStates.selecting_method)
    await state.update_data(unpaid_packages=[pkg.id for pkg in unpaid_packages], total_amount=total_amount)
    
    await message.answer(payment_text, parse_mode="Markdown", reply_markup=get_payment_methods())

@router.callback_query(PaymentStates.selecting_method, F.data.startswith("pay_"))
async def process_payment_method(callback: CallbackQuery, state: FSMContext):
    """Process payment method selection"""
    method = callback.data.split("_")[1]  # payme, click, or cash
    
    data = await state.get_data()
    total_amount = data['total_amount']
    
    if method == "cash":
        # Cash on delivery
        await callback.message.edit_text(
            f"""
💵 **Cash on Delivery Selected**

💰 Amount: ${total_amount:.2f}

✅ Your packages will be marked for cash payment.

**Instructions:**
1. 📦 Bring your packages to our office
2. 💵 Pay ${total_amount:.2f} in cash
3. 🚚 We'll process your shipment immediately

📍 **Office Address:**
Tashkent, Yunusabad district, Amir Temur street 123

⏰ **Working Hours:**
Mon-Fri: 9:00-18:00, Sat: 9:00-15:00

Thank you for choosing Chopar Cargo! 🚚
""",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_keyboard()
        )
        
        # Create payment records
        user = await db.get_user_by_telegram_id(callback.from_user.id)
        for package_id in data['unpaid_packages']:
            package = await db.get_package_by_tracking("")  # We'll get by ID in real implementation
            await db.create_payment(user.id, package_id, package.total_cost if package else 0, "cash")
        
        await state.clear()
        await callback.answer("✅ Cash payment option selected!")
        return
    
    # Online payment (simulated)
    await state.set_state(PaymentStates.processing_payment)
    await state.update_data(method=method)
    
    payment_text = f"""
💳 **Processing {method.title()} Payment**

💰 Amount: ${total_amount:.2f}
🔄 Status: Processing...

Please wait while we connect to {method.title()} payment gateway...
"""
    
    await callback.message.edit_text(payment_text, parse_mode="Markdown")
    await callback.answer(f"Processing {method.title()} payment...")
    
    # Simulate payment processing
    await asyncio.sleep(3)
    
    # Simulate payment result (80% success rate)
    payment_success = random.random() > 0.2
    
    if payment_success:
        transaction_id = f"TXN_{random.randint(100000, 999999)}"
        
        success_text = f"""
✅ **Payment Successful!**

💳 Method: {method.title()}
💰 Amount: ${total_amount:.2f}
🆔 Transaction ID: `{transaction_id}`
📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**Next Steps:**
1. 📦 Your packages are now being processed
2. 🏬 Bring packages to our office
3. 📧 You'll receive tracking updates

📍 **Office Address:**
Tashkent, Yunusabad district, Amir Temur street 123

Thank you for your payment! 🎉
"""
        
        # Create payment records and update package status
        user = await db.get_user_by_telegram_id(callback.from_user.id)
        for package_id in data['unpaid_packages']:
            payment = await db.create_payment(user.id, package_id, total_amount / len(data['unpaid_packages']), method)
            await db.update_payment_status(payment.id, "completed")
            await db.update_package_status(package_id, "warehouse")
        
        await callback.message.edit_text(success_text, parse_mode="Markdown", reply_markup=get_back_to_menu_keyboard())
        
    else:
        error_text = f"""
❌ **Payment Failed**

💳 Method: {method.title()}
💰 Amount: ${total_amount:.2f}
⚠️ Error: Transaction could not be processed

**Possible reasons:**
• Insufficient funds
• Network connection issue
• Payment gateway timeout

**What to do:**
• Try again with the same method
• Try a different payment method
• Contact our operator for assistance

📞 Need help? Contact: +998901234567
"""
        
        await callback.message.edit_text(error_text, parse_mode="Markdown", reply_markup=get_payment_methods())
        await state.set_state(PaymentStates.selecting_method)  # Allow retry
    
    await state.clear()

# Import datetime at the top
from datetime import datetime