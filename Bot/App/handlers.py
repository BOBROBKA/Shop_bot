from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, PreCheckoutQuery
from aiogram.types.labeled_price import LabeledPrice
from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest

import App.keyboards as kb
import App.Database.requests as rq
from App.fsm import Refund
from App.config import settings

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    await message.answer("Добро пожаловать на сайт магазина какого то", reply_markup=kb.main)
    await rq.set_user(message.from_user.id)

@router.message(F.text == 'Вернуть деньги')
async def start_refund(message: Message, state: FSMContext):
    await state.set_state(Refund.start_refund)
    await message.answer("Для того чтобы вернуть звезды введите уникальный код транзакции")

@router.message(Refund.start_refund, F.text)
async def check_refund(message: Message, state: FSMContext):
    await state.set_state(Refund.ask_id)
    refund_id = message.text
    await state.clear()


    try:
        await message.bot.refund_star_payment(
            user_id=message.from_user.id,
            telegram_payment_charge_id=refund_id
        )
        await message.answer(
            "Возврат успешно совершён.",
            reply_markup=kb.to_main,
            message_effect_id="5046509860389126442"
        )
    except TelegramBadRequest as error:
        if "CHARGE_NOT_FOUND" in error.message:
            text = "Код не найден"
        elif "CHARGE_ALREADY_REFUNDED" in error.message:
            text = "Возврат по этому коду уже совершён"
        else:
            text = "Неизвестная ошибка"
        await message.answer(text = text, reply_markup=kb.to_main)
        return

@router.message(F.text == 'Каталог')
async def catalog(message: Message):
    await message.answer('Выберите категорию товара', reply_markup= await kb.categories())

@router.callback_query(F.data.startswith('category_'))
async def show_category(callback: CallbackQuery):
    await callback.answer(f"Вы выбрали категорию")
    await callback.message.edit_text("Выберите товар из категории",reply_markup= await kb.items(callback.data.split('_')[1]))

@router.callback_query(F.data.startswith('item_'))
async def show_category_item(callback: CallbackQuery):
    await callback.answer(f"Вы выбрали предмет")
    current_item = await rq.get_item(callback.data.split('_')[1])
    await callback.message.answer(f"Вы выбрали {current_item.name}. " 
                                  f"\n<blockquote>{current_item.description}</blockquote>"
                                  f"\n<b>Цена: {current_item.price}⭐</b>",
                                  parse_mode = ParseMode.HTML,
                                  reply_markup = await kb.item(callback.data.split('_')[1]))

@router.callback_query(F.data.startswith('sell_'))
async def sell_item(callback: CallbackQuery):
    await callback.message.delete()
    item_data = await rq.get_item(callback.data.split('_')[1])
    price = [LabeledPrice(label=settings.CURRENCY, amount=item_data.price)]
    await callback.message.answer_invoice(
        title=f"Покупка {item_data.name}",
        description=item_data.description,
        prices = price,
        provider_token="",
        payload=f"sold_{item_data.id}",
        currency=settings.CURRENCY,
        reply_markup=await kb.invoice_keyboard(price[0].amount)
    )

@router.pre_checkout_query()
async def pre_checkout_handler(pre_query: PreCheckoutQuery):
    await pre_query.answer(ok=True)

@router.message(F.successful_payment)
async def successful_payment(message: Message):
    await message.answer(f"Оплата прошла успешно.\n"
                         f"Запомните этот код: {message.successful_payment.telegram_payment_charge_id}\n"
                         f"Он пригодится, если вы захотите вернуть звезды назад.",
                         reply_markup=kb.to_main)

@router.callback_query(F.data == 'to_main')
async def to_main(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer("Добро пожаловать на сайт магазина какого то", reply_markup=kb.main)

