import asyncio
import re
import json
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

BOT_TOKEN = "8321849458:AAEz6zJr-WGn3RXkalavPoj0iECvzT7jnu0"
CHANNEL_ID = "@test123456095645"
OWNER_ID = 7841709952

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

URL_REGEX = re.compile(r"https?://\S+")
DB_FILE = "links.json"


def load_links():
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except:
        return set()


def save_links(links):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(list(links), f)


published_links = load_links()


def extract_link(text: str | None):
    if not text:
        return None
    match = URL_REGEX.search(text)
    return match.group(0) if match else None


def open_button(url: str):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔗 Открыть", url=url)]
        ]
    )


@dp.message(CommandStart())
async def start(message: Message):
    if message.from_user.id != OWNER_ID:
        return

    await message.answer(
        "Пришли ссылку, фото с ссылкой или напиши:\n"
        "`10 https://example.com`\n"
        "— опубликую через 10 минут",
        parse_mode="Markdown"
    )


@dp.message()
async def handle_message(message: Message):
    if message.from_user.id != OWNER_ID:
        return

    text = message.text or message.caption
    link = extract_link(text)

    if not link:
        await message.answer("❌ Ссылка не найдена")
        return

    if link in published_links:
        await message.answer("🧠 Эта ссылка уже публиковалась")
        return

    delay_minutes = 0
    if message.text:
        parts = message.text.split()
        if parts[0].isdigit():
            delay_minutes = int(parts[0])
            link = extract_link(" ".join(parts[1:]))

    async def publish():
        if message.photo:
            await bot.send_photo(
                CHANNEL_ID,
                photo=message.photo[-1].file_id,
                caption=f"🔗 {link}",
                reply_markup=open_button(link)
            )
        else:
            await bot.send_message(
                CHANNEL_ID,
                f"🔗 {link}",
                reply_markup=open_button(link)
            )

        published_links.add(link)
        save_links(published_links)

    if delay_minutes > 0:
        await message.answer(f"⏰ Опубликую через {delay_minutes} мин.")
        await asyncio.sleep(delay_minutes * 60)
        await publish()
    else:
        await publish()
        await message.answer("✅ Опубликовано")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
