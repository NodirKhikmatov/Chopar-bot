"""
Utility functions for Chopar Cargo Bot
"""
import asyncio
from typing import List
from datetime import datetime, timedelta

from database.database import db

class NotificationService:
    """Service for sending automatic notifications"""
    
    @staticmethod
    async def send_status_update(bot, user_telegram_id: int, package_tracking: str, old_status: str, new_status: str):
        """Send status update notification to user"""
        try:
            status_messages = {
                "accepted": {
                    "emoji": "📋",
                    "title": "Package Accepted",
                    "message": "Your package has been registered and is being prepared for shipment."
                },
                "warehouse": {
                    "emoji": "🏬", 
                    "title": "In Warehouse",
                    "message": "Your package is now in our warehouse and will be shipped soon."
                },
                "transit": {
                    "emoji": "🚚",
                    "title": "In Transit", 
                    "message": "Your package is on its way to the destination!"
                },
                "border": {
                    "emoji": "🛂",
                    "title": "At Border",
                    "message": "Your package is going through customs clearance."
                },
                "delivered": {
                    "emoji": "✅",
                    "title": "Delivered",
                    "message": "Your package has been successfully delivered!"
                }
            }
            
            status_info = status_messages.get(new_status)
            if not status_info:
                return
            
            notification_text = f"""
{status_info['emoji']} **{status_info['title']}**

📦 Tracking: `{package_tracking}`
📅 Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

{status_info['message']}

Track your package anytime using the 🔎 Track package menu.
"""
            
            await bot.send_message(
                user_telegram_id,
                notification_text,
                parse_mode="Markdown"
            )
            
            # If delivered, request feedback after a short delay
            if new_status == "delivered":
                await asyncio.sleep(300)  # Wait 5 minutes
                package = await db.get_package_by_tracking(package_tracking)
                if package:
                    from handlers.feedback import request_feedback
                    await request_feedback(user_telegram_id, package.id, bot)
                    
        except Exception as e:
            print(f"Error sending notification: {e}")
    
    @staticmethod
    async def check_bonus_eligibility(user_id: int, bot):
        """Check if user is eligible for bonus discount"""
        try:
            packages = await db.get_user_packages(user_id)
            delivered_packages = [pkg for pkg in packages if pkg.status == "delivered"]
            
            from config import config
            if len(delivered_packages) == config.PACKAGES_FOR_BONUS:
                user = await db.get_user_by_id(user_id)
                if user:
                    bonus_text = f"""
🎉 **Congratulations!** 

You've sent {config.PACKAGES_FOR_BONUS} packages and earned a bonus!

🎁 **{config.BONUS_DISCOUNT}% Discount** on your next shipment!

Your bonus points have been updated. Use them on your next package delivery!

Thank you for being a loyal Chopar Cargo customer! 🚚
"""
                    
                    # Update bonus points
                    await db.update_user(user_id, bonus_points=user.bonus_points + 10)
                    
                    await bot.send_message(
                        user.telegram_id,
                        bonus_text,
                        parse_mode="Markdown"
                    )
                    
        except Exception as e:
            print(f"Error checking bonus eligibility: {e}")

def format_phone_number(phone: str) -> str:
    """Format phone number to international format"""
    if not phone:
        return ""
    
    # Remove all non-digit characters
    digits = ''.join(filter(str.isdigit, phone))
    
    # Add country code if missing
    if len(digits) == 9 and not digits.startswith('998'):
        digits = '998' + digits
    elif len(digits) == 10 and digits.startswith('9'):
        digits = '998' + digits
    
    # Format as +998 XX XXX XX XX
    if len(digits) >= 12:
        formatted = f"+{digits[:3]} {digits[3:5]} {digits[5:8]} {digits[8:10]} {digits[10:12]}"
        return formatted
    
    return phone

def validate_weight(weight_str: str) -> tuple[bool, float]:
    """Validate weight input"""
    try:
        weight = float(weight_str)
        if weight <= 0:
            return False, 0.0
        if weight > 50:  # Max 50kg per package
            return False, 0.0
        return True, weight
    except ValueError:
        return False, 0.0

def calculate_delivery_time(delivery_type: str, destination_country: str = "UZ") -> str:
    """Calculate estimated delivery time"""
    base_days = {
        "standard": 7,
        "express": 3
    }
    
    # Add extra days for international destinations
    country_multipliers = {
        "UZ": 1.0,
        "KZ": 1.2,
        "KG": 1.3,
        "TJ": 1.4,
        "RU": 1.5
    }
    
    base = base_days.get(delivery_type, 7)
    multiplier = country_multipliers.get(destination_country, 1.5)
    
    estimated_days = int(base * multiplier)
    return f"{estimated_days-2}-{estimated_days+1} business days"

def generate_receipt(package, payment) -> str:
    """Generate payment receipt text"""
    receipt = f"""
🧾 **Payment Receipt**

**Transaction Details:**
🆔 Transaction ID: `{payment.transaction_id}`
📅 Date: {payment.created_at.strftime('%Y-%m-%d %H:%M:%S')}
💳 Method: {payment.method.title()}
✅ Status: {payment.status.title()}

**Package Information:**
📦 Tracking: `{package.tracking_number}`
👤 Recipient: {package.recipient_name}
⚖️ Weight: {package.weight} kg
🚚 Delivery: {package.delivery_type.title()}

**Payment Breakdown:**
💰 Base Cost: ${package.total_cost:.2f}
💸 **Total Paid: ${payment.amount:.2f}**

**Receipt ID:** RC{payment.id:06d}

Thank you for choosing Chopar Cargo! 🚚
Keep this receipt for your records.
"""
    return receipt

async def simulate_package_status_updates(bot):
    """Simulate automatic package status updates (for demo purposes)"""
    while True:
        try:
            await asyncio.sleep(300)  # Check every 5 minutes
            
            # Get all packages that are not delivered
            # In real implementation, this would be triggered by external systems
            
            print("Checking for packages to update status...")
            
            # This is a simulation - in production, status updates would come from:
            # - Warehouse management system
            # - Logistics partners
            # - Delivery confirmation from couriers
            # - Customs clearance notifications
            
        except Exception as e:
            print(f"Error in status update simulation: {e}")
            await asyncio.sleep(60)  # Wait 1 minute before retrying