import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# Вставьте сюда токен, который выдал @BotFather в Telegram
TOKEN = os.getenv("BOT_TOKEN", "your token")
# Вставьте ваш Telegram ID (можно узнать у @userinfobot), чтобы получать заявки
ADMIN_ID = os.getenv("ADMIN_ID", "")

dp = Dispatcher()


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📋 Услуги и цены", callback_data="prices")],
            [InlineKeyboardButton(text="📝 Оставить заявку", callback_data="order")],
            [InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")],
        ]
    )


def back_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back")]
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n"
        "Это пробный бизнес-бот. Он умеет показывать услуги, контакты и принимать заявки.\n\n"
        "Выберите раздел:",
        reply_markup=main_menu(),
    )


@dp.callback_query(F.data == "prices")
async def show_prices(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "<b>Наши услуги (пример):</b>\n\n"
        "• Бот-визитка — от 10 000 ₸\n"
        "• Бот для записи / заявок — от 25 000 ₸\n"
        "• Мини-магазин в Telegram — от 50 000 ₸\n\n"
        "Нажмите «Назад», чтобы вернуться в меню.",
        parse_mode="HTML",
        reply_markup=back_menu(),
    )
    await callback.answer()


@dp.callback_query(F.data == "contacts")
async def show_contacts(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "<b>Контакты (пример):</b>\n\n"
        "📱 Телефон: +7 (700) 000-00-00\n"
        "💬 Менеджер: @username\n"
        "🕒 Работаем: ежедневно с 9:00 до 21:00",
        parse_mode="HTML",
        reply_markup=back_menu(),
    )
    await callback.answer()


@dp.callback_query(F.data == "order")
async def ask_order(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "Напишите в одном сообщении:\n"
        "<b>Имя, телефон и что вас интересует</b>.\n\n"
        "Я передам заявку менеджеру.",
        parse_mode="HTML",
        reply_markup=back_menu(),
    )
    await callback.answer()


@dp.callback_query(F.data == "back")
async def go_back(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "Выберите раздел:",
        reply_markup=main_menu(),
    )
    await callback.answer()


@dp.message(F.text)
async def handle_lead(message: Message, bot: Bot) -> None:
    user = message.from_user
    username = f"@{user.username}" if user.username else "без username"
    lead_text = (
        "🔥 <b>Новая заявка из бота!</b>\n\n"
        f"От: {user.full_name} ({username})\n"
        f"Сообщение: {message.text}"
    )

    if ADMIN_ID.isdigit():
        await bot.send_message(chat_id=int(ADMIN_ID), text=lead_text, parse_mode="HTML")

    await message.answer(
        "Спасибо! ✅ Ваша заявка принята (в пробной версии она также выведена в консоль).",
        reply_markup=main_menu(),
    )
    logging.info("Получена заявка от %s (%s): %s", user.full_name, username, message.text)


async def main() -> None:
    if TOKEN == "":
        print(
            "Ошибка: сначала получите токен у @BotFather в Telegram "
            "и вставьте его в переменную TOKEN в файле bot.py."
        )
        return

    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=TOKEN)
    print("Бот запущен! Откройте его в Telegram и нажмите /start. Для остановки нажмите Ctrl+C.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())