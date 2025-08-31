import logging
import os
from aiogram import Bot, Dispatcher, types
from aiogram.utils.executor import start_webhook
import asyncpg

logging.basicConfig(level=logging.INFO)

API_TOKEN = os.getenv("API_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")
WEBHOOK_HOST = os.getenv("WEBHOOK_HOST")   # bv. https://mijnbot.onrender.com
WEBHOOK_PATH = f"/webhook/{API_TOKEN}"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"

WEBAPP_HOST = "0.0.0.0"
WEBAPP_PORT = int(os.getenv("PORT", 5000))

CHANNEL_LINK = "https://t.me/myometvbot"
PRIVATE_GROUP = "https://t.me/+GBef4zESkcdmODdk"

bot = Bot(token=API_TOKEN, parse_mode="HTML")
dp = Dispatcher(bot)

db = None  # Postgres pool


async def init_db():
    global db
    db = await asyncpg.create_pool(DATABASE_URL)
    async with db.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS referrals (
                user_id BIGINT PRIMARY KEY,
                count INT DEFAULT 0,
                refs BIGINT[]
            )
        """)


async def get_ref_data(user_id: int):
    async with db.acquire() as conn:
        row = await conn.fetchrow("SELECT count, refs FROM referrals WHERE user_id=$1", user_id)
        if row:
            return dict(row)
        else:
            await conn.execute("INSERT INTO referrals (user_id, count, refs) VALUES ($1, 0, '{}')", user_id)
            return {"count": 0, "refs": []}


async def add_referral(referrer_id: int, new_user_id: int):
    async with db.acquire() as conn:
        row = await conn.fetchrow("SELECT count, refs FROM referrals WHERE user_id=$1", referrer_id)
        if not row:
            await conn.execute("INSERT INTO referrals (user_id, count, refs) VALUES ($1, 0, '{}')", referrer_id)
            row = {"count": 0, "refs": []}
        if new_user_id not in row["refs"]:
            new_count = row["count"] + 1
            new_refs = row["refs"] + [new_user_id]
            await conn.execute(
                "UPDATE referrals SET count=$1, refs=$2 WHERE user_id=$3",
                new_count, new_refs, referrer_id
            )
            return new_count
    return None


@dp.message_handler(commands=['start'])
async def start_cmd(msg: types.Message):
    args = msg.get_args()
    user_id = msg.from_user.id

    if args.startswith("ref"):
        referrer_id = int(args.replace("ref", ""))
        if referrer_id != user_id:
            new_count = await add_referral(referrer_id, user_id)
            if new_count:
                await bot.send_message(referrer_id, f"✅ Nieuwe invite! Totaal: {new_count}/2")

    data = await get_ref_data(user_id)
    count = data["count"]

    if count < 2:
        btn = types.InlineKeyboardButton(
            f"Share to unlock Instructions ({count}/2)",
            url=f"https://t.me/myometvbot?start=ref{user_id}"
        )
        markup = types.InlineKeyboardMarkup().add(btn)
    else:
        btn = types.InlineKeyboardButton("🚀 Open de instructions", url=PRIVATE_GROUP)
        markup = types.InlineKeyboardMarkup().add(btn)

    await msg.answer(
        "Please share this channel to 2 others to unlock the button to get access to our request group:",
        reply_markup=markup
    )


async def on_startup(dp):
    await init_db()
    await bot.set_webhook(WEBHOOK_URL)


async def on_shutdown(dp):
    await bot.delete_webhook()
    await db.close()


if __name__ == '__main__':
    start_webhook(
        dispatcher=dp,
        webhook_path=WEBHOOK_PATH,
        on_startup=on_startup,
        on_shutdown=on_shutdown,
        skip_updates=True,
        host=WEBAPP_HOST,
        port=WEBAPP_PORT,
    )
