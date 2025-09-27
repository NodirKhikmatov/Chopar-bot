"""
Package-related handlers for Chopar Cargo Bot
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, Location, Contact
from aiogram.fsm.context import FSMContext
from datetime import datetime

from database.database import db
from states import SendPackageStates, TrackPackageStates
from keyboards import (get_main_menu, get_delivery_type_keyboard, 
                      get_confirmation_keyboard, get_location_keyboard, 
                      get_contact_keyboard, get_back_to_menu_keyboard)

router = Router()

# Send Package Flow
@router.message(F.text == "📦 Send a package")
async def start_send_package(message: Message, state: FSMContext):
    """Start send package process"""
    await state.set_state(SendPackageStates.waiting_for_recipient_name)
    
    text = """
📦 **Send a Package**

Let's start with the recipient information.

👤 **Step 1/6: Recipient Name**

Please enter the full name of the person who will receive the package:
"""
    
    await message.answer(text, parse_mode="Markdown", reply_markup=get_main_menu())

@router.message(SendPackageStates.waiting_for_recipient_name)
async def process_recipient_name(message: Message, state: FSMContext):
    """Process recipient name"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    await state.update_data(recipient_name=message.text)
    await state.set_state(SendPackageStates.waiting_for_recipient_phone)
    
    text = """
📱 **Step 2/6: Recipient Phone**

Please provide the recipient's phone number.

You can share your contact or enter manually:
"""
    
    await message.answer(text, reply_markup=get_contact_keyboard())

@router.message(SendPackageStates.waiting_for_recipient_phone, F.contact)
async def process_recipient_phone_contact(message: Message, state: FSMContext):
    """Process recipient phone from contact"""
    await state.update_data(recipient_phone=message.contact.phone_number)
    await ask_for_address(message, state)

@router.message(SendPackageStates.waiting_for_recipient_phone, F.text == "✍️ Enter Manually")
async def ask_manual_phone(message: Message, state: FSMContext):
    """Ask for manual phone entry"""
    await message.answer("📱 Please enter the recipient's phone number:", reply_markup=get_main_menu())

@router.message(SendPackageStates.waiting_for_recipient_phone)
async def process_recipient_phone_text(message: Message, state: FSMContext):
    """Process recipient phone as text"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    await state.update_data(recipient_phone=message.text)
    await ask_for_address(message, state)

async def ask_for_address(message: Message, state: FSMContext):
    """Ask for recipient address"""
    await state.set_state(SendPackageStates.waiting_for_recipient_address)
    
    text = """
📍 **Step 3/6: Recipient Address**

Please provide the complete delivery address.

You can share location or enter manually:
"""
    
    await message.answer(text, reply_markup=get_location_keyboard())

@router.message(SendPackageStates.waiting_for_recipient_address, F.location)
async def process_recipient_address_location(message: Message, state: FSMContext):
    """Process recipient address from location"""
    location = message.location
    address = f"Coordinates: {location.latitude}, {location.longitude}"
    await state.update_data(recipient_address=address)
    await ask_for_description(message, state)

@router.message(SendPackageStates.waiting_for_recipient_address, F.text == "✍️ Enter Manually")
async def ask_manual_address(message: Message, state: FSMContext):
    """Ask for manual address entry"""
    await message.answer("📍 Please enter the complete delivery address:", reply_markup=get_main_menu())

@router.message(SendPackageStates.waiting_for_recipient_address)
async def process_recipient_address_text(message: Message, state: FSMContext):
    """Process recipient address as text"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    await state.update_data(recipient_address=message.text)
    await ask_for_description(message, state)

async def ask_for_description(message: Message, state: FSMContext):
    """Ask for package description"""
    await state.set_state(SendPackageStates.waiting_for_description)
    
    text = """
📝 **Step 4/6: Package Description**

Please describe what you're sending:

Examples:
• Clothes and accessories
• Electronics (laptop, phone)  
• Documents
• Gifts and souvenirs
• etc.

⚠️ Prohibited items: hazardous materials, liquids, weapons
"""
    
    await message.answer(text, parse_mode="Markdown", reply_markup=get_main_menu())

@router.message(SendPackageStates.waiting_for_description)
async def process_description(message: Message, state: FSMContext):
    """Process package description"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    await state.update_data(description=message.text)
    await state.set_state(SendPackageStates.waiting_for_weight)
    
    text = """
⚖️ **Step 5/6: Package Weight**

Please enter the approximate weight of your package in kilograms (kg):

Examples:
• 0.5 (for 500 grams)
• 1.2 (for 1.2 kg)
• 3 (for 3 kg)

💡 Accurate weight helps us calculate the exact cost.
"""
    
    await message.answer(text, parse_mode="Markdown", reply_markup=get_main_menu())

@router.message(SendPackageStates.waiting_for_weight)
async def process_weight(message: Message, state: FSMContext):
    """Process package weight"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    try:
        weight = float(message.text)
        if weight <= 0:
            await message.answer("❌ Weight must be greater than 0. Please enter a valid weight:")
            return
        
        await state.update_data(weight=weight)
        await state.set_state(SendPackageStates.waiting_for_delivery_type)
        
        text = f"""
🚚 **Step 6/6: Delivery Type**

Package weight: **{weight} kg**

Choose your delivery option:
"""
        
        await message.answer(text, parse_mode="Markdown", reply_markup=get_delivery_type_keyboard())
        
    except ValueError:
        await message.answer("❌ Invalid weight format. Please enter a number (e.g., 1.5):")

@router.callback_query(SendPackageStates.waiting_for_delivery_type, F.data.startswith("delivery_"))
async def process_delivery_type(callback: CallbackQuery, state: FSMContext):
    """Process delivery type selection"""
    delivery_type = callback.data.split("_")[1]  # "standard" or "express"
    
    await state.update_data(delivery_type=delivery_type)
    await state.set_state(SendPackageStates.waiting_for_confirmation)
    
    # Get all data for confirmation
    data = await state.get_data()
    
    # Calculate cost
    from config import config
    base_cost = data['weight'] * config.TARIFFS[delivery_type]
    
    confirmation_text = f"""
📋 **Order Confirmation**

**Recipient Information:**
👤 Name: {data['recipient_name']}
📱 Phone: {data['recipient_phone']}
📍 Address: {data['recipient_address']}

**Package Details:**
📦 Description: {data['description']}
⚖️ Weight: {data['weight']} kg
🚚 Delivery: {delivery_type.title()}

**Cost Calculation:**
💰 Base cost: ${base_cost:.2f}
💳 **Total: ${base_cost:.2f}**

Confirm your order?
"""
    
    await callback.message.edit_text(confirmation_text, parse_mode="Markdown", reply_markup=get_confirmation_keyboard())
    await callback.answer()

@router.callback_query(SendPackageStates.waiting_for_confirmation, F.data == "confirm_order")
async def confirm_order(callback: CallbackQuery, state: FSMContext):
    """Confirm and create the order"""
    data = await state.get_data()
    
    # Get user
    user = await db.get_user_by_telegram_id(callback.from_user.id)
    
    # Create package
    package = await db.create_package(
        user_id=user.id,
        recipient_name=data['recipient_name'],
        recipient_phone=data['recipient_phone'],
        recipient_address=data['recipient_address'],
        description=data['description'],
        weight=data['weight'],
        delivery_type=data['delivery_type']
    )
    
    success_text = f"""
✅ **Order Created Successfully!**

📋 **Tracking Number: `{package.tracking_number}`**

**Package Details:**
👤 Recipient: {package.recipient_name}
📱 Phone: {package.recipient_phone}
📍 Address: {package.recipient_address}
📦 Description: {package.description}
⚖️ Weight: {package.weight} kg
🚚 Delivery: {package.delivery_type.title()}
💰 Total Cost: ${package.total_cost:.2f}

**Next Steps:**
1. 💳 Make payment using "Payment" menu
2. 📦 Bring your package to our office
3. 🔎 Track status with your tracking number

📍 **Our Office:** 
Tashkent, Yunusabad district, Amir Temur street 123

⏰ **Working Hours:** 
Mon-Fri: 9:00-18:00, Sat: 9:00-15:00

Thank you for choosing Chopar Cargo! 🚚
"""
    
    await state.clear()
    await callback.message.edit_text(success_text, parse_mode="Markdown", reply_markup=get_back_to_menu_keyboard())
    await callback.answer("✅ Order created successfully!")

@router.callback_query(SendPackageStates.waiting_for_confirmation, F.data == "cancel_order")
async def cancel_order(callback: CallbackQuery, state: FSMContext):
    """Cancel the order"""
    await state.clear()
    await callback.message.edit_text("❌ Order cancelled. Returning to main menu...")
    await callback.message.answer("🏠 Main Menu", reply_markup=get_main_menu())
    await callback.answer("Order cancelled")

# Track Package
@router.message(F.text == "🔎 Track package")
async def start_track_package(message: Message, state: FSMContext):
    """Start package tracking"""
    await state.set_state(TrackPackageStates.waiting_for_tracking_number)
    
    text = """
🔎 **Track Your Package**

Please enter your tracking number:

📋 Tracking numbers look like: **CC12345678**

You received this number when you created your shipment.
"""
    
    await message.answer(text, parse_mode="Markdown", reply_markup=get_main_menu())

@router.message(TrackPackageStates.waiting_for_tracking_number)
async def process_tracking_number(message: Message, state: FSMContext):
    """Process tracking number and show package status"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    tracking_number = message.text.strip().upper()
    
    # Find package
    package = await db.get_package_by_tracking(tracking_number)
    
    if not package:
        await message.answer(
            f"❌ Package with tracking number `{tracking_number}` not found.\n\n"
            "Please check the number and try again.",
            parse_mode="Markdown"
        )
        return
    
    # Status mapping with emojis and descriptions
    status_info = {
        "accepted": ("📋", "Accepted", "Your package has been registered in our system"),
        "warehouse": ("🏬", "In Warehouse", "Package is being prepared for shipment"),
        "transit": ("🚚", "In Transit", "Package is on the way to destination"),
        "border": ("🛂", "At Border", "Package is going through customs"),
        "delivered": ("✅", "Delivered", "Package has been successfully delivered")
    }
    
    emoji, status_name, description = status_info.get(package.status, ("❓", "Unknown", "Status unknown"))
    
    # Calculate days since creation
    days_since = (datetime.utcnow() - package.created_at).days
    
    status_text = f"""
📦 **Package Status**

**Tracking Number:** `{package.tracking_number}`

**Current Status:** {emoji} **{status_name}**
📝 {description}

**Package Details:**
👤 Recipient: {package.recipient_name}
📱 Phone: {package.recipient_phone}
📍 Address: {package.recipient_address[:50]}{'...' if len(package.recipient_address) > 50 else ''}
📦 Description: {package.description}
⚖️ Weight: {package.weight} kg
🚚 Delivery Type: {package.delivery_type.title()}
💰 Cost: ${package.total_cost:.2f}

**Timeline:**
📅 Created: {package.created_at.strftime('%Y-%m-%d %H:%M')}
📅 Last Updated: {package.updated_at.strftime('%Y-%m-%d %H:%M')}
⏱️ Days in system: {days_since}

**Status History:**
📋 Accepted → 🏬 Warehouse → 🚚 Transit → 🛂 Border → ✅ Delivered

Need help? Contact our operator! 📞
"""
    
    await state.clear()
    await message.answer(status_text, parse_mode="Markdown", reply_markup=get_back_to_menu_keyboard())