"""
Feedback system handlers for Chopar Cargo Bot
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.database import db
from states import FeedbackStates
from keyboards import get_rating_keyboard, get_back_to_menu_keyboard, get_main_menu

router = Router()

async def request_feedback(user_telegram_id: int, package_id: int, bot):
    """Request feedback from user after delivery (called by notification system)"""
    try:
        package = await db.get_package_by_tracking("")  # Get by ID in real implementation
        if not package:
            return
        
        feedback_text = f"""
📦 **Package Delivered Successfully!**

Tracking: `{package.tracking_number}`
👤 Delivered to: {package.recipient_name}

🌟 **How was our service?**

Please rate your experience with Chopar Cargo:
"""
        
        # Create FSM context for this user
        from aiogram.fsm.storage.memory import SimpleEventIsolation
        from aiogram.fsm.storage.base import StorageKey
        from main import dp
        
        storage_key = StorageKey(bot_id=bot.id, chat_id=user_telegram_id, user_id=user_telegram_id)
        await dp.storage.set_state(storage_key, FeedbackStates.waiting_for_rating)
        await dp.storage.set_data(storage_key, {"package_id": package_id})
        
        await bot.send_message(
            user_telegram_id,
            feedback_text,
            parse_mode="Markdown",
            reply_markup=get_rating_keyboard()
        )
        
    except Exception as e:
        print(f"Error requesting feedback: {e}")

@router.callback_query(FeedbackStates.waiting_for_rating, F.data.startswith("rating_"))
async def process_rating(callback: CallbackQuery, state: FSMContext):
    """Process user rating"""
    rating = int(callback.data.split("_")[1])
    
    await state.update_data(rating=rating)
    await state.set_state(FeedbackStates.waiting_for_comment)
    
    stars = "⭐" * rating
    
    comment_text = f"""
🌟 **Thank you for rating us!**

Your rating: {stars} ({rating}/5)

📝 **Optional: Leave a comment**

Tell us more about your experience:
• What did you like?
• What could we improve?
• Any suggestions?

You can also skip this step by clicking "Skip Comment".
"""
    
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    keyboard = InlineKeyboardBuilder()
    keyboard.row(InlineKeyboardButton(text="⏭️ Skip Comment", callback_data="skip_comment"))
    
    await callback.message.edit_text(comment_text, parse_mode="Markdown", reply_markup=keyboard.as_markup())
    await callback.answer(f"Thank you for rating us {rating} stars!")

@router.message(FeedbackStates.waiting_for_comment)
async def process_comment(message: Message, state: FSMContext):
    """Process user comment"""
    data = await state.get_data()
    rating = data['rating']
    package_id = data['package_id']
    comment = message.text
    
    # Save feedback to database
    user = await db.get_user_by_telegram_id(message.from_user.id)
    await db.create_feedback(user.id, package_id, rating, comment)
    
    # Update user bonus points based on rating
    if rating >= 4:
        bonus_points = 5 if rating == 5 else 3
        await db.update_user(user.id, bonus_points=user.bonus_points + bonus_points)
        bonus_text = f"\n🎁 **Bonus:** +{bonus_points} points for your positive feedback!"
    else:
        bonus_text = ""
    
    stars = "⭐" * rating
    
    thank_you_text = f"""
🙏 **Feedback Submitted Successfully!**

Your rating: {stars} ({rating}/5)
📝 Your comment: "{comment}"

We truly appreciate your feedback! It helps us improve our service.{bonus_text}

**What happens next:**
• Our team reviews all feedback
• We use your suggestions to improve
• High ratings help other customers trust us

Thank you for choosing Chopar Cargo! 🚚

Ready to send another package? 📦
"""
    
    await state.clear()
    await message.answer(thank_you_text, parse_mode="Markdown", reply_markup=get_main_menu())

@router.callback_query(FeedbackStates.waiting_for_comment, F.data == "skip_comment")
async def skip_comment(callback: CallbackQuery, state: FSMContext):
    """Skip comment and finalize feedback"""
    data = await state.get_data()
    rating = data['rating']
    package_id = data['package_id']
    
    # Save feedback without comment
    user = await db.get_user_by_telegram_id(callback.from_user.id)
    await db.create_feedback(user.id, package_id, rating, None)
    
    # Update user bonus points based on rating
    if rating >= 4:
        bonus_points = 5 if rating == 5 else 3
        await db.update_user(user.id, bonus_points=user.bonus_points + bonus_points)
        bonus_text = f"\n🎁 **Bonus:** +{bonus_points} points for your positive feedback!"
    else:
        bonus_text = ""
    
    stars = "⭐" * rating
    
    thank_you_text = f"""
🙏 **Thank You for Your Rating!**

Your rating: {stars} ({rating}/5)

We appreciate you taking the time to rate our service!{bonus_text}

Thank you for choosing Chopar Cargo! 🚚

Ready to send another package? 📦
"""
    
    await state.clear()
    await callback.message.edit_text(thank_you_text, parse_mode="Markdown", reply_markup=get_back_to_menu_keyboard())
    await callback.answer("Thank you for your feedback!")

# Import missing items
from aiogram.types import InlineKeyboardButton