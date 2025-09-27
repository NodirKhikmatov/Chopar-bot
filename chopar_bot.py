#!/usr/bin/env python3
"""
Chopar Cargo Bot - PostgreSQL Pool va OCR bilan
"""

import asyncio
import logging
import random
import os
import json
import pandas as pd
import asyncpg
import easyocr

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandStart
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile
from config import config  # DB va BOT token

# ---------------- CONFIG ----------------
ADMIN_IDS = config.ADMIN_IDS

# ---------------- LOGGING ----------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------- FSM ----------------
class PackageStates(StatesGroup):
    waiting_for_recipient_name = State()
    waiting_for_recipient_phone = State()
    waiting_for_recipient_address = State()
    waiting_for_description = State()
    waiting_for_weight = State()

class TrackStates(StatesGroup):
    waiting_for_tracking_number = State()

# ---------------- BOT INIT ----------------
bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# ---------------- OCR INIT ----------------
reader = easyocr.Reader(['en', 'ko'], gpu=False)

# ---------------- DATABASE ----------------
DB_CONFIG = {
    "user": config.DB_USER,
    "password": config.DB_PASSWORD,
    "database": config.DB_NAME,
    "host": config.DB_HOST,
    "port": config.DB_PORT,
}

db_pool: asyncpg.pool.Pool = None

async def init_db_pool():
    global db_pool
    db_pool = await asyncpg.create_pool(**DB_CONFIG)
    async with db_pool.acquire() as conn:
        # Users table (ensure)
        await conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT UNIQUE NOT NULL,
            name VARCHAR(100) DEFAULT '',
            phone VARCHAR(20),
            address TEXT,
            bonus_points INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT NOW()
        );
        """)
        # Packages table (ensure)
        await conn.execute("""
        CREATE TABLE IF NOT EXISTS packages (
            tracking_number TEXT PRIMARY KEY,
            user_id INT REFERENCES users(id),
            recipient_name TEXT,
            recipient_phone TEXT,
            recipient_address TEXT,
            description TEXT,
            weight REAL,
            delivery_type TEXT DEFAULT 'standard',
            total_cost REAL,
            status_steps JSONB DEFAULT '[]',
            current_step INT DEFAULT 0
        );
        """)

# ---------------- USER HELPER ----------------
async def ensure_user_and_get_id(telegram_id: int, name: str = "") -> int:
    """Ensure user exists in DB, return primary key id."""
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            INSERT INTO users (telegram_id, name)
            VALUES ($1, $2)
            ON CONFLICT (telegram_id) DO UPDATE
                SET name = EXCLUDED.name
            RETURNING id
        """, telegram_id, name)
        return row["id"]

# ---------------- PACKAGE CRUD ----------------
async def insert_package(package):
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO packages(
                tracking_number, user_id, recipient_name, recipient_phone,
                recipient_address, description, weight, delivery_type,
                total_cost, status_steps, current_step
            ) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)
        """,
        package["tracking_number"],
        package["user_id"],
        package["recipient_name"],
        package.get("recipient_phone", ""),
        package["recipient_address"],
        package["description"],
        package["weight"],
        package.get("delivery_type", "standard"),
        package["total_cost"],
        json.dumps(package.get("status_steps", ["✅ Yuk qabul qilindi"])),
        package.get("current_step", 0)
        )

async def get_all_packages():
    async with db_pool.acquire() as conn:
        return await conn.fetch("SELECT * FROM packages")

async def get_all_user_telegram_ids() -> list[int]:
    async with db_pool.acquire() as conn:
        rows = await conn.fetch("SELECT telegram_id FROM users")
        return [r["telegram_id"] for r in rows]

async def get_package(tracking_number):
    async with db_pool.acquire() as conn:
        return await conn.fetchrow("SELECT * FROM packages WHERE tracking_number=$1", tracking_number)

async def update_package_step(tracking_number: str, step: int):
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE packages SET current_step=$1 WHERE tracking_number=$2", step, tracking_number)

# ---------------- BOT HANDLERS ----------------
@dp.message(CommandStart())
async def start_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🚚 <b>Chopar Cargo Botiga xush kelibsiz!</b>\n\n"
        "Xizmatlarni tanlang:\n"
        "• /send - Yuk jo'natish\n"
        "• /track - Yukni kuzatish\n"
        "• /contact - Operator bilan bog‘lanish\n"
        "• /restart - Botni qayta ishga tushirish (Admin)\n"
        "• /export_excell - Excel fayl yaratish (Admin)\n"
        "Boshlash uchun komanda tanlang! 🚀"
    )

@dp.message(Command("send"))
async def send_handler(message: types.Message, state: FSMContext):
    await state.set_state(PackageStates.waiting_for_recipient_name)
    await message.answer("📦 1/5-qadam: Qabul qiluvchi ismini kiriting:")

@dp.message(PackageStates.waiting_for_recipient_name)
async def process_recipient_name(message: types.Message, state: FSMContext):
    if message.text.startswith("/"):
        await message.answer("⚠️ Iltimos, haqiqiy ism kiriting, komandalar emas.")
        return
    await state.update_data(recipient_name=message.text)
    await state.set_state(PackageStates.waiting_for_recipient_phone)
    await message.answer("✅ Ism saqlandi.\n2/5-qadam: Telefon raqamini kiriting:")

@dp.message(PackageStates.waiting_for_recipient_phone)
async def process_recipient_phone(message: types.Message, state: FSMContext):
    if message.text.startswith("/"):
        await message.answer("⚠️ Iltimos, haqiqiy telefon raqamini kiriting.")
        return
    await state.update_data(recipient_phone=message.text)
    await state.set_state(PackageStates.waiting_for_recipient_address)
    await message.answer("✅ Telefon raqami saqlandi.\n3/5-qadam: Koreadagi Manzilni kiriting (text yoki rasm):")

@dp.message(PackageStates.waiting_for_recipient_address)
async def process_address(message: types.Message, state: FSMContext):
    if message.photo:
        os.makedirs("photos", exist_ok=True)
        photo = message.photo[-1]
        file_path = f"photos/{photo.file_id}.jpg"
        await message.bot.download(photo, destination=file_path)
        results = reader.readtext(file_path, detail=0)
        text = " ".join(results).strip() or "[Rasmda matn topilmadi]"
        await state.update_data(recipient_address=text)
        await message.answer(f"✅ Manzil OCR orqali saqlandi:\n📍 <b>{text}</b>")
    else:
        await state.update_data(recipient_address=message.text)
        await message.answer("✅ Manzil matn sifatida saqlandi.")
    await state.set_state(PackageStates.waiting_for_description)
    await message.answer("4/5-qadam: Yuk tavsifini kiriting:")

@dp.message(PackageStates.waiting_for_description)
async def process_description(message: types.Message, state: FSMContext):
    if message.text.startswith("/"):
        await message.answer("⚠️ Iltimos, haqiqiy tavsif kiriting.")
        return
    await state.update_data(description=message.text)
    await state.set_state(PackageStates.waiting_for_weight)
    await message.answer("✅ Tavsif saqlandi.\n5/5-qadam: Yuk og‘irligini kg da kiriting:")

@dp.message(PackageStates.waiting_for_weight)
async def process_weight(message: types.Message, state: FSMContext):
    try:
        weight = float(message.text)
        await state.update_data(weight=weight)
        data = await state.get_data()
        total_cost = weight * 5000
        tracking_number = f"CC{random.randint(10000000,99999999)}"

        # Ensure user exists in DB and get PK id
        user_db_id = await ensure_user_and_get_id(message.from_user.id, message.from_user.full_name)

        await insert_package({
            "tracking_number": tracking_number,
            "user_id": user_db_id,
            "recipient_name": data["recipient_name"],
            "recipient_phone": data["recipient_phone"],
            "recipient_address": data["recipient_address"],
            "description": data["description"],
            "weight": weight,
            "delivery_type": "standard",
            "total_cost": total_cost,
            "status_steps": [
                "✅ Yuk qabul qilindi",
                "📦 Omborxona jo‘natildi",
                "🌍 Tashqi bojxona to‘landi",
                "🚚 Yetkazib berish yo‘lida",
                "🎉 Yetkazildi"
            ],
            "current_step": 0
        })

        await message.answer(
            f"📦 Yuk yaratildi!\n\n"
            f"Qabul qiluvchi: {data['recipient_name']}\n"
            f"Telefon: {data['recipient_phone']}\n"
            f"Manzil: {data['recipient_address']}\n"
            f"Yuk malumotlari: {data['description']}\n"
            f"Og‘irlik: {weight} kg\n"
            f"Umumiy summa: {total_cost} krw\n"
            f"Tracking raqami: <code>{tracking_number}</code>\n\n"
            "🚚 Paketni kuzatish uchun /track\n"
            "☎️ Operator bilan bog‘lanish uchun /contact"
        )
        await state.clear()
    except ValueError:
        await message.answer("⚠️ Noto‘g‘ri qiymat. Og‘irlikni raqam bilan kiriting.")

# ---------------- TRACK ----------------
@dp.message(Command("track"))
async def track_handler(message: types.Message, state: FSMContext):
    await state.set_state(TrackStates.waiting_for_tracking_number)
    await message.answer("🔎 Tracking raqamingizni kiriting (masalan: CC12345678):")

@dp.message(TrackStates.waiting_for_tracking_number)
async def process_tracking_number(message: types.Message, state: FSMContext):
    tracking_number = message.text.strip().upper()
    package = await get_package(tracking_number)
    if not package:
        await message.answer(f"❌ Paket {tracking_number} topilmadi.")
    else:
        current_step = package["current_step"]
        status_steps = json.loads(package["status_steps"])
        await message.answer(
            f"📦 Tracking raqami: {tracking_number}\n\n"
            f"Holat:\n{status_steps[current_step]}"
        )
    await state.clear()

# ---------------- CONTACT ----------------
@dp.message(Command("contact"))
async def contact_handler(message: types.Message):
    await message.answer("☎️ Operator bilan bog‘lanish: @Chopar_cargo_direct, +8210-4406-1201")

# ---------------- EXPORT EXCEL ----------------
@dp.message(Command("export_excell"))
async def export_excell_handler(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Faqat adminlar fayl yaratishi mumkin.")
        return

    packages = await get_all_packages()
    if not packages:
        await message.answer("📦 Hozircha yuklar mavjud emas.")
        return

    data = []
    for p in packages:
        status_steps = json.loads(p["status_steps"])
        data.append({
            "Tracking raqami": p["tracking_number"],
            "Qabul qiluvchi": p["recipient_name"],
            "Telefon": p["recipient_phone"],
            "Manzil": p["recipient_address"],
            "Yuk tavsifi": p["description"],
            "Og'irligi (kg)": p["weight"],
            "Yetkazib berish turi": p["delivery_type"],
            "Narxi (krw)": p["total_cost"],
            "Hozirgi holat": status_steps[p["current_step"]],
        })

    df = pd.DataFrame(data)
    excel_file = "packages.xlsx"
    df.to_excel(excel_file, index=False)
    await message.answer_document(FSInputFile(excel_file))



# ---------------- BROADCAST ----------------
@dp.message(Command("broadcast"))
async def broadcast_handler(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Faqat adminlar barcha foydalanuvchilarga xabar yuborishi mumkin.")
        return

    text = message.text.replace("/broadcast", "").strip()
    if not text:
        await message.answer("⚠️ Xabar matnini kiriting: /broadcast Sizning matningiz")
        return

    user_telegram_ids = await get_all_user_telegram_ids()
    sent_count = 0
    skipped = 0
    for tg_id in set(user_telegram_ids):
        try:
            await bot.send_message(tg_id, f"📢 Admindan xabar:\n{text}")
            sent_count += 1
        except Exception as e:
            logger.warning(f"Failed to send broadcast to {tg_id}: {e}")
            skipped += 1
    await message.answer(f"✅ Xabar {sent_count} foydalanuvchiga yuborildi. ⛔ O'tkazib yuborildi: {skipped}")

# ---------------- FALLBACK ----------------
@dp.message()
async def fallback_handler(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is not None:
        return
    if message.text.startswith("/"):
        await message.answer(f"❓ Noma'lum komanda: {message.text}\n/start bilan boshlang")
    else:
        user_telegram_ids = await get_all_user_telegram_ids()
        for tg_id in set(user_telegram_ids):
            if tg_id == message.from_user.id:
                continue
            try:
                await bot.send_message(tg_id, f"📢 Xabar:\n{message.text}")
            except Exception as e:
                logger.warning(f"Failed to forward message to {tg_id}: {e}")
        await message.answer("✅ Xabaringiz barcha foydalanuvchilarga yuborildi.")

# ---------------- MAIN ----------------
async def main():
    await init_db_pool()
    logger.info("🚀 Chopar Cargo Bot ishga tushmoqda...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
