from aiogram.utils.keyboard import InlineKeyboardBuilder


TURNOFF_k = InlineKeyboardBuilder()
TURNOFF_k.button(text="yea ✅", callback_data="TURNOFF:okay_go")
TURNOFF_k.button(text="nay ⛔", callback_data="TURNOFF:nevermind")
TURNOFF_k.adjust(1, 1)
TURNOFF_k = TURNOFF_k.as_markup()

__all__ = ("TURNOFF_k",)
