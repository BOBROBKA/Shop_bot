from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from App.Database.requests import get_categories, get_category_items, get_item

main = ReplyKeyboardMarkup(keyboard = [
    [KeyboardButton(text='Каталог')],
    [KeyboardButton(text='Вернуть деньги')]
], one_time_keyboard = True, resize_keyboard = True)

to_main = InlineKeyboardMarkup(inline_keyboard = [
    [InlineKeyboardButton(text="На главную", callback_data='to_main')]
])

async def invoice_keyboard(amount):
    keyboard = InlineKeyboardMarkup(inline_keyboard = [
        [InlineKeyboardButton(text=f"Купить за {amount}⭐",pay=True)],
        [InlineKeyboardButton(text="На главную", callback_data="to_main")]
    ])
    return keyboard

async def categories():
    all_categories = await get_categories()
    builder = InlineKeyboardBuilder()
    for category in all_categories:
        builder.add(InlineKeyboardButton(text=category.name, callback_data=f"category_{category.id}"))
    builder.add(InlineKeyboardButton(text='На главную', callback_data='to_main'))
    return builder.adjust(2).as_markup()

async def items(category_id):
    all_items = await get_category_items(category_id)
    builder = InlineKeyboardBuilder()
    for current_item in all_items:
        builder.add(InlineKeyboardButton(text=current_item.name, callback_data=f"item_{current_item.id}"))
    builder.add(InlineKeyboardButton(text='На главную', callback_data='to_main'))
    return builder.adjust(2).as_markup()

async def item(item_id):
    current_item = await get_item(item_id)
    keyboard = InlineKeyboardMarkup(inline_keyboard = [
        [InlineKeyboardButton(text = "Купить", callback_data=f"sell_{current_item.id}")],
        [InlineKeyboardButton(text = "На главную", callback_data=f"to_main")]
    ])
    return keyboard
