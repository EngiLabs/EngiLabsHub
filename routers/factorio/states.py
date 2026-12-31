from aiogram.fsm.state import State, StatesGroup


class TURNOFF(StatesGroup):
    PROCEED = State()


class CLI(StatesGroup):
    AWAITING = State()
