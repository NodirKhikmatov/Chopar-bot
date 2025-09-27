#!/usr/bin/env python3
"""
Chopar Cargo - Real Telegram Bot Application
Full implementation with database and real handlers
"""

import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Import handlers
from handlers.basic import router as basic_router
from handlers.packages import router as packages_router
from handlers.payment import router as payment_router
from handlers.profile import router as profile_router
from handlers.feedback import router as feedback_router

# Import database
from database.database import db
from config import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Main function to run the bot"""
    
    # Check if bot token is set
    if config.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ Please set your BOT_TOKEN in the .env file!")
        logger.info("📝 Get your bot token from @BotFather on Telegram")
        return
    
    # Initialize bot and dispatcher
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Include routers
    dp.include_router(basic_router)
    dp.include_router(packages_router)
    dp.include_router(payment_router)
    dp.include_router(profile_router)
    dp.include_router(feedback_router)
    
    try:
        # Initialize database
        logger.info("🔧 Initializing database...")
        await db.init_db()
        logger.info("✅ Database initialized successfully")
        
        # Start bot
        logger.info("🚀 Starting Chopar Cargo Bot...")
        logger.info("📦 Features available:")
        logger.info("   - Send Package Workflow")
        logger.info("   - Package Tracking")
        logger.info("   - User Profile Management")
        logger.info("   - Payment Processing")
        logger.info("   - Feedback System")
        logger.info("   - Bonus System")
        
        # Delete webhook and start polling
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
        
    except Exception as e:
        logger.error(f"❌ Bot error: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user")
        sys.exit(0)
