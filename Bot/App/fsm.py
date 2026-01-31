from aiogram.fsm.state import StatesGroup, State

class Refund(StatesGroup):
    start_refund = State()
    ask_id = State()