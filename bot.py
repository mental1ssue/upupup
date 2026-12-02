import asyncio
import os
import re
import sys

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

load_dotenv()

TOKEN_RE = re.compile(r"^\d+:[A-Za-z0-9_-]+$")


def read_token() -> str:
    token = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")
    if TOKEN_RE.fullmatch(token):
        return token

    print(
        "Токен в файле .env указан неверно.\n"
        "В @BotFather скопируйте API Token и вставьте его одной строкой, без кавычек:\n"
        "BOT_TOKEN=123456789:AAH...\n"
        "В токене должно быть ровно одно двоеточие.",
        file=sys.stderr,
    )
    raise SystemExit(1)


async def main() -> None:
    bot = Bot(token=read_token())
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer("UP NEWS — бот успешно запущен!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
