import asyncio
import random
from aiogram import Bot, Dispatcher, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage

TOKEN = "8255989814:AAHpKYY9Deu0Gg3eo_YoqfD_n-45doMMRWs"

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ================= GAME DATA =================

games = {}

# 8 ta rasm (2 martadan)
image_list = [
    "images/card1.png",
    "images/card2.png",
    "images/card3.png",
    "images/card4.png",
    "images/card5.png",
    "images/card6.png",
    "images/card7.png",
    "images/card8.png"
] * 2

random.shuffle(image_list)

# ================= BOARD =================

def create_game(user_id):
    board = list(range(16))
    random.shuffle(board)

    games[user_id] = {
        "board": board,
        "opened": [],
        "selected": []
    }


def get_keyboard(user_id):
    game = games[user_id]
    opened = game["opened"]

    buttons = []

    for i in range(16):
        text = "✅" if i in opened else "🎴"

        buttons.append(
            InlineKeyboardButton(
                text=text,
                callback_data=f"move_{i}"
            )
        )

    return InlineKeyboardMarkup(
        inline_keyboard=[buttons[i:i+4] for i in range(0, 16, 4)]
    )

# ================= START =================

@dp.message(Command("start"))
async def start_game(message: types.Message):
    user_id = message.from_user.id

    create_game(user_id)

    await message.answer(
        "🧠 Brain Game boshlandi!\nBir xil kartalarni toping!",
        reply_markup=get_keyboard(user_id)
    )

# ================= PLAY =================

@dp.callback_query(F.data.startswith("move_"))
async def play(callback: types.CallbackQuery):
    user_id = callback.from_user.id

    if user_id not in games:
        await callback.answer("O'yin boshlanmagan!")
        return

    index = int(callback.data.split("_")[1])
    game = games[user_id]

    if index in game["opened"] or index in game["selected"]:
        await callback.answer()
        return

    game["selected"].append(index)

    # Rasm yuborish
    photo = FSInputFile(image_list[index])
    await callback.message.answer_photo(photo)

    if len(game["selected"]) == 2:
        a, b = game["selected"]

        if image_list[a] == image_list[b]:
            game["opened"].extend([a, b])

        game["selected"] = []

    if len(game["opened"]) == 16:
        await callback.message.answer("🎉 Siz yutdingiz!")
        games.pop(user_id, None)
        return

    try:
        await callback.message.edit_reply_markup(
            reply_markup=get_keyboard(user_id)
        )
    except:
        pass

    await callback.answer()

# ================= RUN =================

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

