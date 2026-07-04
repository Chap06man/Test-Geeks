from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from src.keyboards import register_kb, confirm_kb

router = Router()

users_data = {}


# FSM состояния
class Registration(StatesGroup):
    name = State()
    age = State()


# /start
@router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Привет! Это бот регистрации.",
        reply_markup=register_kb()
    )


# /help
@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "/start - начать\n"
        "/help - помощь\n"
        "/profile - профиль"
    )


# /profile
@router.message(Command("profile"))
async def profile(message: Message):
    user_id = message.from_user.id

    if user_id in users_data:
        data = users_data[user_id]
        await message.answer(f"Имя: {data['name']}\nВозраст: {data['age']}")
    else:
        await message.answer("Ты не зарегистрирован. Нажми /start")


# старт регистрации
@router.callback_query(F.data == "register")
async def register(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await state.set_state(Registration.name)
    await callback.message.answer("Введите ваше имя:")


# имя
@router.message(Registration.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)

    await state.set_state(Registration.age)
    await message.answer("Введите ваш возраст:")


# возраст
@router.message(Registration.age)
async def get_age(message: Message, state: FSMContext):

    if not message.text.isdigit():
        await message.answer("Возраст должен быть числом. Попробуйте ещё раз:")
        return

    await state.update_data(age=int(message.text))

    data = await state.get_data()

    await message.answer(
        f"Ваши данные:\nИмя: {data['name']}\nВозраст: {data['age']}",
        reply_markup=confirm_kb()
    )


# подтвердить
@router.callback_query(F.data == "confirm")
async def confirm(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    data = await state.get_data()
    user_id = callback.from_user.id

    users_data[user_id] = data

    await state.clear()

    await callback.message.answer("Регистрация завершена!")


# начать заново
@router.callback_query(F.data == "restart")
async def restart(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await state.set_state(Registration.name)
    await callback.message.answer("Начнём заново. Введите имя:")