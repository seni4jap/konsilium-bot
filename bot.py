import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "0"))

PRODUCTS = [
    "Консалтинговый проект",
    "Обучение / тренинг",
    "Аудит",
    "Стратегическая сессия",
    "Комплексный проект",
    "Другое",
]
WORK_FORMATS = ["Выездной", "Онлайн", "Смешанный"]

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class Brief(StatesGroup):
    product = State()
    client_name = State()
    client_contact = State()
    client_phone = State()
    project_desc = State()
    work_format = State()
    start_date = State()
    end_date = State()
    milestones = State()
    budget = State()
    payment_schedule = State()
    payment_special = State()
    individual_terms = State()
    risks = State()
    extra_info = State()


def make_keyboard(options, prefix="opt"):
    buttons = [[InlineKeyboardButton(text=opt, callback_data=f"{prefix}:{i}:{opt}")] for i, opt in enumerate(options)]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привет! Это бот передачи проекта в производство.\n\nВыберите продукт:",
        reply_markup=make_keyboard(PRODUCTS, prefix="product"),
    )
    await state.set_state(Brief.product)


@dp.callback_query(Brief.product, F.data.startswith("product:"))
async def got_product(callback: CallbackQuery, state: FSMContext):
    value = callback.data.split(":", 2)[2]
    await state.update_data(product=value)
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"Продукт: {value}\n\nКак называется организация-клиент?")
    await state.set_state(Brief.client_name)
    await callback.answer()


@dp.message(Brief.client_name)
async def got_client_name(message: Message, state: FSMContext):
    await state.update_data(client_name=message.text)
    await message.answer("Контактное лицо (ФИО и должность)?")
    await state.set_state(Brief.client_contact)


@dp.message(Brief.client_contact)
async def got_client_contact(message: Message, state: FSMContext):
    await state.update_data(client_contact=message.text)
    await message.answer("Телефон и email?")
    await state.set_state(Brief.client_phone)


@dp.message(Brief.client_phone)
async def got_client_phone(message: Message, state: FSMContext):
    await state.update_data(client_phone=message.text)
    await message.answer("Суть проекта (что делаем, для кого, зачем):")
    await state.set_state(Brief.project_desc)


@dp.message(Brief.project_desc)
async def got_project_desc(message: Message, state: FSMContext):
    await state.update_data(project_desc=message.text)
    await message.answer("Формат работы:", reply_markup=make_keyboard(WORK_FORMATS, prefix="format"))
    await state.set_state(Brief.work_format)


@dp.callback_query(Brief.work_format, F.data.startswith("format:"))
async def got_work_format(callback: CallbackQuery, state: FSMContext):
    value = callback.data.split(":", 2)[2]
    await state.update_data(work_format=value)
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"Формат: {value}\n\nДата старта?")
    await state.set_state(Brief.start_date)
    await callback.answer()


@dp.message(Brief.start_date)
async def got_start_date(message: Message, state: FSMContext):
    await state.update_data(start_date=message.text)
    await message.answer("Дата завершения?")
    await state.set_state(Brief.end_date)


@dp.message(Brief.end_date)
async def got_end_date(message: Message, state: FSMContext):
    await state.update_data(end_date=message.text)
    await message.answer("Промежуточные дедлайны? (если нет — нет)")
    await state.set_state(Brief.milestones)


@dp.message(Brief.milestones)
async def got_milestones(message: Message, state: FSMContext):
    await state.update_data(milestones=message.text)
    await message.answer("Сумма договора (руб.)?")
    await state.set_state(Brief.budget)


@dp.message(Brief.budget)
async def got_budget(message: Message, state: FSMContext):
    await state.update_data(budget=message.text)
    await message.answer("График оплаты?")
    await state.set_state(Brief.payment_schedule)


@dp.message(Brief.payment_schedule)
async def got_payment_schedule(message: Message, state: FSMContext):
    await state.update_data(payment_schedule=message.text)
    await message.answer("Особые условия по оплате? (если нет — нет)")
    await state.set_state(Brief.payment_special)


@dp.message(Brief.payment_special)
async def got_payment_special(message: Message, state: FSMContext):
    await state.update_data(payment_special=message.text)
    await message.answer("Индивидуальные договорённости? (если нет — нет)")
    await state.set_state(Brief.individual_terms)


@dp.message(Brief.individual_terms)
async def got_individual_terms(message: Message, state: FSMContext):
    await state.update_data(individual_terms=message.text)
    await message.answer("Риски или сложности? (если нет — нет)")
    await state.set_state(Brief.risks)


@dp.message(Brief.risks)
async def got_risks(message: Message, state: FSMContext):
    await state.update_data(risks=message.text)
    await message.answer("Что ещё важно знать производству? (если нет — нет)")
    await state.set_state(Brief.extra_info)


@dp.message(Brief.extra_info)
async def got_extra_info(message: Message, state: FSMContext):
    await state.update_data(extra_info=message.text)
    data = await state.get_data()
    await state.clear()

    brief = (
        "📋 <b>НОВЫЙ ПРОЕКТ — БРИФ ПЕРЕДАЧИ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎯 <b>Продукт:</b> {data['product']}\n\n"
        "👤 <b>КЛИЕНТ</b>\n"
        f"Организация: {data['client_name']}\n"
        f"Контакт: {data['client_contact']}\n"
        f"Телефон/email: {data['client_phone']}\n\n"
        "📁 <b>ПРОЕКТ</b>\n"
        f"Суть: {data['project_desc']}\n"
        f"Формат: {data['work_format']}\n\n"
        "📅 <b>СРОКИ</b>\n"
        f"Старт: {data['start_date']}\n"
        f"Финиш: {data['end_date']}\n"
        f"Дедлайны: {data['milestones']}\n\n"
        "💰 <b>ФИНАНСЫ</b>\n"
        f"Сумма: {data['budget']} руб.\n"
        f"График: {data['payment_schedule']}\n"
        f"Особые условия: {data['payment_special']}\n\n"
        "⚡ <b>ОСОБЕННОСТИ</b>\n"
        f"Договорённости: {data['individual_terms']}\n"
        f"Риски: {data['risks']}\n"
        f"Доп.: {data['extra_info']}\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Передал: @{message.from_user.username or message.from_user.full_name}"
    )

    try:
        await bot.send_message(chat_id=ADMIN_CHAT_ID, text=brief, parse_mode="HTML")
        await message.answer("Бриф отправлен! Для нового проекта — /start")
    except Exception as e:
        logging.error(f"Ошибка: {e}")
        await message.answer(f"Не удалось отправить:\n\n{brief}", parse_mode="HTML")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
