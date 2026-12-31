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

# Токен и ID администраторов безопасно берутся из переменных окружения Bothost
TOKEN = os.getenv("BOT_TOKEN", "")
# Можно указать один ID или несколько через запятую: 123456789,987654321
ADMIN_IDS = [
    int(item.strip())
    for item in os.getenv("ADMIN_ID", "").split(",")
    if item.strip().isdigit()
]

dp = Dispatcher()


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📸 Залы и цены", callback_data="halls")],
            [InlineKeyboardButton(text="💡 Доп. услуги", callback_data="services")],
            [InlineKeyboardButton(text="📅 Забронировать съёмку", callback_data="book")],
            [InlineKeyboardButton(text="📍 Адрес и контакты", callback_data="contacts")],
        ]
    )


def back_menu(show_book: bool = True) -> InlineKeyboardMarkup:
    buttons = []
    if show_book:
        buttons.append(
            [InlineKeyboardButton(text="📅 Забронировать", callback_data="book")]
        )
    buttons.append(
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back")]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        f"Здравствуйте, {message.from_user.first_name}! ✨\n\n"
        "Добро пожаловать в фотостудию <b>«СВЕТ»</b>.\n"
        "Здесь можно посмотреть залы, узнать цены и за минуту оставить заявку на бронь.\n\n"
        "Выберите раздел:",
        parse_mode="HTML",
        reply_markup=main_menu(),
    )


@dp.callback_query(F.data == "halls")
async def show_halls(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "📸 <b>Наши залы и стоимость аренды</b>\n\n"
        "• <b>Зал «Лофт» (65 м²)</b> — 2 000 ₽ / час\n"
        "  Большие окна, кирпичная стена, диван, 2 импульсных источника.\n\n"
        "• <b>Зал «Циклорама» (50 м²)</b> — 2 300 ₽ / час\n"
        "  Белая циклорама 4×5 м, цветные фильтры, постоянный и импульсный свет.\n\n"
        "• <b>Зал «Минимал» (45 м²)</b> — 1 800 ₽ / час\n"
        "  Светлые стены, циклорама-угол, кресла, идеально для портретов и брендов.\n\n"
        "<i>В будни от 3 часов действует скидка 10%.</i>",
        parse_mode="HTML",
        reply_markup=back_menu(show_book=True),
    )
    await callback.answer()


@dp.callback_query(F.data == "services")
async def show_services(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "💡 <b>Дополнительные услуги</b>\n\n"
        "• Работа штатного фотографа — <b>от 5 000 ₽ / час</b>\n"
        "• Макияж и укладка — <b>3 500 ₽</b>\n"
        "• Подбор образа со стилистом — <b>от 4 000 ₽</b>\n"
        "• Ретушь фотографий — <b>350 ₽ / кадр</b>\n"
        "• Аренда доп. света / дым-машины — <b>500 ₽ / съёмка</b>\n"
        "• Гримерное место (1 час до съёмки) — <b>бесплатно</b>",
        parse_mode="HTML",
        reply_markup=back_menu(show_book=True),
    )
    await callback.answer()


@dp.callback_query(F.data == "contacts")
async def show_contacts(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "📍 <b>Адрес и контакты</b>\n\n"
        "🏠 Адрес: ул. Центральная, д. 15, вход со двора, 3 этаж\n"
        "🕒 Режим работы: ежедневно с 09:00 до 22:00\n"
        "📱 Телефон / WhatsApp: +7 (900) 000-00-00\n"
        "💬 Администратор: @studio_admin\n\n"
        "Свободные окна и бронь — по кнопке ниже 👇",
        parse_mode="HTML",
        reply_markup=back_menu(show_book=True),
    )
    await callback.answer()


@dp.callback_query(F.data == "book")
async def ask_booking(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        "📅 <b>Бронирование съёмки</b>\n\n"
        "Напишите одним сообщением:\n"
        "1. Ваше имя и телефон\n"
        "2. Нужный зал (Лофт / Циклорама / Минимал)\n"
        "3. Желаемую дату, время и длительность\n"
        "4. Нужны ли фотограф, визажист или доп. свет\n\n"
        "<i>Например: Анна, +7 999 123-45-67, зал Лофт, 15 января с 14:00 на 2 часа, без фотографа.</i>",
        parse_mode="HTML",
        reply_markup=back_menu(show_book=False),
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
async def handle_booking(message: Message, bot: Bot) -> None:
    user = message.from_user
    username = f"@{user.username}" if user.username else "без username"
    lead_text = (
        "🔥 <b>Новая заявка на бронь (Фотостудия «СВЕТ»)</b>\n\n"
        f"👤 Клиент: {user.full_name} ({username})\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"📝 Заявка:\n{message.text}"
    )

    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=lead_text,
                parse_mode="HTML",
            )
        except Exception as e:
            logging.error("Не удалось отправить заявку админу %s: %s", admin_id, e)

    await message.answer(
        "Спасибо! ✅ Заявка на бронь принята.\n"
        "Администратор проверит свободное время и скоро с вами свяжется.",
        reply_markup=main_menu(),
    )
    logging.info("Заявка от %s (%s): %s", user.full_name, username, message.text)


async def main() -> None:
    if not TOKEN or TOKEN == "your token":
        print(
            "Ошибка: переменная окружения BOT_TOKEN не задана. "
            "Добавьте BOT_TOKEN в настройках Bothost."
        )
        return

    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=TOKEN)
    print("Бот фотостудии «СВЕТ» запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
