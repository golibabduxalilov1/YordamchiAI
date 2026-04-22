from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="Bugungi tadbirlar"),
                KeyboardButton(text="Xabar yuborish"),
            ],
        ],
        resize_keyboard=True,
    )
