"""
Profile management handlers for Chopar Cargo Bot
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.database import db
from states import ProfileStates
from keyboards import get_main_menu, get_profile_menu, get_back_to_menu_keyboard

router = Router()

@router.message(F.text == "👤 My profile")
async def show_profile(message: Message, state: FSMContext):
    """Show user profile"""
    user = await db.get_user_by_telegram_id(message.from_user.id)
    
    if not user:
        await message.answer("❌ User not found. Please use /start to register.")
        return
    
    # Get user's package count
    packages = await db.get_user_packages(user.id)
    package_count = len(packages)
    
    # Calculate bonus status
    from config import config
    packages_until_bonus = max(0, config.PACKAGES_FOR_BONUS - package_count)
    
    profile_text = f"""
👤 **My Profile**

**Personal Information:**
📝 Name: {user.name or 'Not set'}
📱 Phone: {user.phone or 'Not set'}
📍 Address: {user.address or 'Not set'}

**Account Statistics:**
📦 Total Packages: {package_count}
🎁 Bonus Points: {user.bonus_points}
💎 Status: {'VIP Member' if package_count >= config.PACKAGES_FOR_BONUS else 'Regular Member'}

**Bonus System:**
{f'🎉 You have bonus discount available!' if packages_until_bonus == 0 else f'📈 {packages_until_bonus} more packages until bonus discount'}

**Recent Activity:**
"""
    
    # Add recent packages info
    if packages:
        profile_text += "\n**Last 3 Packages:**\n"
        for pkg in packages[:3]:
            status_emoji = {"accepted": "📋", "warehouse": "🏬", "transit": "🚚", 
                          "border": "🛂", "delivered": "✅"}.get(pkg.status, "❓")
            profile_text += f"• {pkg.tracking_number} - {status_emoji} {pkg.status.title()}\n"
    else:
        profile_text += "\n📦 No packages sent yet. Start with 'Send a package'!"
    
    await state.set_state(ProfileStates.viewing_profile)
    await message.answer(profile_text, parse_mode="Markdown", reply_markup=get_profile_menu())

@router.callback_query(ProfileStates.viewing_profile, F.data == "edit_name")
async def edit_name_start(callback: CallbackQuery, state: FSMContext):
    """Start name editing"""
    await state.set_state(ProfileStates.editing_name)
    await callback.message.edit_text(
        "✏️ **Edit Name**\n\nPlease enter your new name:",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_keyboard()
    )
    await callback.answer()

@router.message(ProfileStates.editing_name)
async def process_new_name(message: Message, state: FSMContext):
    """Process new name"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    user = await db.get_user_by_telegram_id(message.from_user.id)
    await db.update_user(user.id, name=message.text)
    
    await state.clear()
    await message.answer(
        f"✅ Name updated successfully to: **{message.text}**",
        parse_mode="Markdown",
        reply_markup=get_main_menu()
    )

@router.callback_query(ProfileStates.viewing_profile, F.data == "edit_phone")
async def edit_phone_start(callback: CallbackQuery, state: FSMContext):
    """Start phone editing"""
    await state.set_state(ProfileStates.editing_phone)
    await callback.message.edit_text(
        "📱 **Edit Phone**\n\nPlease enter your new phone number:",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_keyboard()
    )
    await callback.answer()

@router.message(ProfileStates.editing_phone)
async def process_new_phone(message: Message, state: FSMContext):
    """Process new phone"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    user = await db.get_user_by_telegram_id(message.from_user.id)
    await db.update_user(user.id, phone=message.text)
    
    await state.clear()
    await message.answer(
        f"✅ Phone updated successfully to: **{message.text}**",
        parse_mode="Markdown",
        reply_markup=get_main_menu()
    )

@router.callback_query(ProfileStates.viewing_profile, F.data == "edit_address")
async def edit_address_start(callback: CallbackQuery, state: FSMContext):
    """Start address editing"""
    await state.set_state(ProfileStates.editing_address)
    await callback.message.edit_text(
        "📍 **Edit Address**\n\nPlease enter your new address:",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_keyboard()
    )
    await callback.answer()

@router.message(ProfileStates.editing_address)
async def process_new_address(message: Message, state: FSMContext):
    """Process new address"""
    if message.text == "🔙 Main Menu":
        await state.clear()
        await message.answer("🏠 Main Menu", reply_markup=get_main_menu())
        return
    
    user = await db.get_user_by_telegram_id(message.from_user.id)
    await db.update_user(user.id, address=message.text)
    
    await state.clear()
    await message.answer(
        f"✅ Address updated successfully to: **{message.text}**",
        parse_mode="Markdown",
        reply_markup=get_main_menu()
    )

@router.callback_query(ProfileStates.viewing_profile, F.data == "my_packages")
async def show_my_packages(callback: CallbackQuery, state: FSMContext):
    """Show user's packages"""
    user = await db.get_user_by_telegram_id(callback.from_user.id)
    packages = await db.get_user_packages(user.id)
    
    if not packages:
        await callback.message.edit_text(
            "📦 **My Packages**\n\nYou haven't sent any packages yet.\n\nUse 'Send a package' to get started!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_keyboard()
        )
        await callback.answer()
        return
    
    packages_text = "📦 **My Packages**\n\n"
    
    for pkg in packages[:10]:  # Show last 10 packages
        status_emoji = {"accepted": "📋", "warehouse": "🏬", "transit": "🚚", 
                       "border": "🛂", "delivered": "✅"}.get(pkg.status, "❓")
        
        packages_text += f"""
**{pkg.tracking_number}**
{status_emoji} {pkg.status.title()}
👤 To: {pkg.recipient_name}
📅 {pkg.created_at.strftime('%Y-%m-%d')}
💰 ${pkg.total_cost:.2f}
---
"""
    
    if len(packages) > 10:
        packages_text += f"\n... and {len(packages) - 10} more packages"
    
    await callback.message.edit_text(
        packages_text,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_keyboard()
    )
    await callback.answer()