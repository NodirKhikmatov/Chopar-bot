"""
Keyboard layouts for Chopar Cargo Bot
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

def get_main_menu() -> ReplyKeyboardMarkup:
    """Main menu keyboard"""
    builder = ReplyKeyboardBuilder()
    
    # First row
    builder.row(
        KeyboardButton(text="📦 Send a package"),
        KeyboardButton(text="🔎 Track package")
    )
    
    # Second row
    builder.row(
        KeyboardButton(text="💰 Tariffs"),
        KeyboardButton(text="👤 My profile")
    )
    
    # Third row
    builder.row(
        KeyboardButton(text="💳 Payment"),
        KeyboardButton(text="❓ FAQ")
    )
    
    # Fourth row
    builder.row(
        KeyboardButton(text="📞 Contact operator")
    )
    
    return builder.as_markup(resize_keyboard=True)

def get_delivery_type_keyboard() -> InlineKeyboardMarkup:
    """Delivery type selection keyboard"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="📦 Standard ($5/kg)", callback_data="delivery_standard"),
        InlineKeyboardButton(text="⚡ Express ($8/kg)", callback_data="delivery_express")
    )
    
    return builder.as_markup()

def get_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Order confirmation keyboard"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="✅ Confirm", callback_data="confirm_order"),
        InlineKeyboardButton(text="❌ Cancel", callback_data="cancel_order")
    )
    
    return builder.as_markup()

def get_profile_menu() -> InlineKeyboardMarkup:
    """Profile menu keyboard"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="✏️ Edit Name", callback_data="edit_name"),
        InlineKeyboardButton(text="📱 Edit Phone", callback_data="edit_phone")
    )
    builder.row(
        InlineKeyboardButton(text="📍 Edit Address", callback_data="edit_address"),
        InlineKeyboardButton(text="📦 My Packages", callback_data="my_packages")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Back to Menu", callback_data="back_to_menu")
    )
    
    return builder.as_markup()

def get_payment_methods() -> InlineKeyboardMarkup:
    """Payment methods keyboard"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="💳 Payme", callback_data="pay_payme"),
        InlineKeyboardButton(text="💰 Click", callback_data="pay_click")
    )
    builder.row(
        InlineKeyboardButton(text="💵 Cash on Delivery", callback_data="pay_cash")
    )
    
    return builder.as_markup()

def get_rating_keyboard() -> InlineKeyboardMarkup:
    """Rating keyboard (1-5 stars)"""
    builder = InlineKeyboardBuilder()
    
    for i in range(1, 6):
        stars = "⭐" * i
        builder.add(InlineKeyboardButton(text=stars, callback_data=f"rating_{i}"))
    
    builder.adjust(5)
    return builder.as_markup()

def get_back_to_menu_keyboard() -> InlineKeyboardMarkup:
    """Simple back to menu keyboard"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="🔙 Back to Menu", callback_data="back_to_menu")
    )
    
    return builder.as_markup()

def get_location_keyboard() -> ReplyKeyboardMarkup:
    """Location sharing keyboard"""
    builder = ReplyKeyboardBuilder()
    
    builder.row(
        KeyboardButton(text="📍 Share Location", request_location=True),
        KeyboardButton(text="✍️ Enter Manually")
    )
    
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)

def get_contact_keyboard() -> ReplyKeyboardMarkup:
    """Contact sharing keyboard"""
    builder = ReplyKeyboardBuilder()
    
    builder.row(
        KeyboardButton(text="📱 Share Contact", request_contact=True),
        KeyboardButton(text="✍️ Enter Manually")
    )
    
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)