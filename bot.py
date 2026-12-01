import asyncio
import json
import os
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.types import Message

BOT_TOKEN = "9278751035:AAF3TdVu71i2aAM3a-BD2-RbduWBmd0_fjM"
ADMIN_ID = 6320248828
DB_FILE = "db.json"

router = Router()


def load_db() -> list:
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_db(data: list) -> None:
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_admin(user_id: int | None) -> bool:
    return user_id == ADMIN_ID


async def send_sub_prompt(message: Message) -> None:
    await message.answer("Bu funksiya hozircha faqat admin uchun mavjud.")


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Assalomu alaykum! Bot ishga tushdi.\n"
        "Kod yoki nom bo‘yicha qidirish uchun matn yuboring."
    )


@router.message(F.text)
async def direct_search_by_code_or_name(message: Message) -> None:
    user_id = message.from_user.id if message.from_user else None
    if not is_admin(user_id):
        await send_sub_prompt(message)
        return

    query = (message.text or "").strip().lower()
    if not query:
        return

    db = load_db()
    matches = [
        item
        for item in db
        if query in str(item.get("code", "")).lower()
        or query in str(item.get("title", "")).lower()
    ]

    if not matches:
        await message.answer("Bundan kod yoki nom topilmadi.")
        return

    for item in matches[:5]:
        caption = f"🎬 {item.get('title', 'Nomsiz')} | Kod: {item.get('code', '-')}"
        video_id = item.get("video_id")
        if video_id:
            await message.answer_video(video=video_id, caption=caption)
        else:
            await message.answer(caption)


async def main() -> None:
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
