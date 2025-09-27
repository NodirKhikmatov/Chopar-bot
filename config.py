import os
from dotenv import load_dotenv
import urllib.parse as up

load_dotenv()

class Config:
    # Bot configuration
    BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
    
    # Database URL
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://khikmatovnodir@localhost/chopar_cargo"
    )
    
    # Parse DATABASE_URL
    url = up.urlparse(DATABASE_URL)
    DB_USER = url.username
    DB_PASSWORD = url.password
    DB_NAME = url.path[1:]  # remove leading '/'
    DB_HOST = url.hostname
    DB_PORT = url.port or 5432
    
    # Payment configuration (simulated)
    PAYME_MERCHANT_ID = os.getenv("PAYME_MERCHANT_ID", "test_merchant")
    CLICK_MERCHANT_ID = os.getenv("CLICK_MERCHANT_ID", "test_click")
    
    # Bot settings
    ADMIN_IDS = [7960013054,1132148903 ]  # Add admin Telegram IDs here
    
    # Tariffs (per kg in USD)
    TARIFFS = {
        "standard": 5.0,
        "express": 8.0,
        "extra_insurance": 2.0,
        "packaging": 1.0
    }
    
    # Bonus system
    PACKAGES_FOR_BONUS = 5
    BONUS_DISCOUNT = 10  # 10% discount
    
    # Operator contact
    OPERATOR_PHONE = "+998901234567"
    OPERATOR_USERNAME = "@chopar_operator"

# Initialize config
config = Config()
