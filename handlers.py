import logging
from aiogram import types, Router, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from database import quiz_data, get_user_state, reset_user_state, update_user_score


logger = logging.getLogger(__name__)
router = Router()


def generate_options_keyboard(answer_options, right_answer):
    """Генерация клавиатуры с вариантами ответов"""
    builder = InlineKeyboardBuilder()

    for option in answer_options:
        if option == right_answer:
            builder.add(types.InlineKeyboardButton(
                text=option,
                callback_data="right_answer")
            )
        else:
            builder.add(types.InlineKeyboardButton(
                text=option,
                callback_data="wrong_answer")
            )

    builder.adjust(1)
    return builder.as_markup()

async def show_question(message: types.Message, user_id: int):
    """Показать текущий вопрос"""
    try:
        
        state = get_user_state(user_id)
        current_index = state['current_question']
        
        if current_index >= len(quiz_data):
            # Квиз завершен
            score = state['score']
            total = len(quiz_data)
            percentage = (score / total * 100) if total > 0 else 0
            
            await message.answer(
                f"🏆 Квиз завершен!\n\n"
                f"📊 Ваш результат: {score}/{total}\n"
                f"📈 Процент правильных: {percentage:.1f}%\n\n"
                f"Начать новый квиз: /quiz"
            )
            return
        
        # Получаем текущий вопрос
        question = quiz_data[current_index]
        correct_option = question['options'][question['correct_option']]
        
        # Создаем клавиатуру
        keyboard = generate_options_keyboard(question['options'], correct_option)
        
        await message.answer(
            f"❓ Вопрос {current_index + 1}/{len(quiz_data)}\n\n"
            f"{question['question']}",
            reply_markup=keyboard
        )
        
    except Exception as e:
        logger.error(f"Ошибка в show_question: {e}")
        await message.answer("Произошла ошибка. Попробуйте /quiz")

@router.callback_query(F.data == "right_answer")
async def handle_right_answer(callback: types.CallbackQuery):
    """Обработчик правильного ответа"""
    user_id = callback.from_user.id
    
    # Убираем клавиатуру
    await callback.message.edit_reply_markup(reply_markup=None)
    
    await callback.message.answer("✅ Верно!")
    
    # Обновляем счет
    update_user_score(user_id, is_correct=True)
    
    # Показываем следующий вопрос
    await show_question(callback.message, user_id)

@router.callback_query(F.data == "wrong_answer")
async def handle_wrong_answer(callback: types.CallbackQuery):
    """Обработчик неправильного ответа"""
    user_id = callback.from_user.id
    state = get_user_state(user_id)
    current_index = state['current_question']
    
    # Убираем клавиатуру
    await callback.message.edit_reply_markup(reply_markup=None)
    
    # Показываем правильный ответ
    if current_index < len(quiz_data):
        question = quiz_data[current_index]
        correct_answer = question['options'][question['correct_option']]
        await callback.message.answer(f"❌ Неправильно. Правильный ответ: {correct_answer}")
    else:
        await callback.message.answer("❌ Неправильно.")
    
    # Обновляем счет
    update_user_score(user_id, is_correct=False)
    
    # Показываем следующий вопрос
    await show_question(callback.message, user_id)

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    """Команда /start"""
    builder = ReplyKeyboardBuilder()
    builder.add(types.KeyboardButton(text="🎮 Начать квиз"))
    builder.add(types.KeyboardButton(text="📊 Мой прогресс"))
    builder.adjust(2)
    
    await message.answer(
        "👋 Привет! Я бот для квиза по Python.\n\n"
        "Проверь свои знания о языке программирования Python.\n\n"
        "Доступные команды:\n"
        "• /quiz - начать новый квиз\n"
        "• /progress - посмотреть прогресс\n"
        "• /help - помощь\n\n"
        "Или используй кнопки ниже 👇",
        reply_markup=builder.as_markup(resize_keyboard=True)
    )

@router.message(F.text == "🎮 Начать квиз")
@router.message(Command("quiz"))
async def cmd_quiz(message: types.Message):
    """Начать новый квиз"""
    user_id = message.from_user.id
    
    # Сбрасываем прогресс (in-memory version)
    reset_user_state(user_id)
    
    
    # Отправка изображения перед началом квиза 
    try:
        await message.answer_photo(
            
photo="https://storage.yandexcloud.net/bucket999/quiz_bot_picture.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=YCAJEI5jXQsqNlQPKnnNyvYBd%2F20251226%2Fru-central1%2Fs3%2Faws4_request&X-Amz-Date=20251226T011923Z&X-Amz-Expires=2592000&X-Amz-Signature=fa0299bcf4c028d1c7467324d4568294553dc608b7a723fed9a02b7dbb8f3c75&X-Amz-SignedHeaders=host&response-content-disposition=attachment",

            caption=" Отлично! Давай начнем квиз по Python! (Загружено из Yandex Object Storage)"
        )
    except Exception as e:
        logger.error(f"Не удалось отправить фото: {e}")
        # If photo fails, send a text message instead
        await message.answer(" Отлично! Давай начнем квиз по Python!")
    # --- END ---

    await show_question(message, user_id)

@router.message(F.text == " Мой прогресс")
@router.message(Command("progress"))
async def cmd_progress(message: types.Message):
    """Показать прогресс"""
    user_id = message.from_user.id
    state = get_user_state(user_id)
    
    current_question = state['current_question']
    score = state['score']
    total = len(quiz_data)
    
    if current_question < total:
        await message.answer(
            f" Ваш прогресс:\n\n"
            f" Текущий вопрос: {current_question + 1}/{total}\n"
            f" Правильных ответов: {score}\n\n"
            f"Продолжайте в том же духе! 💪"
        )
    else:
        percentage = (score / total * 100) if total > 0 else 0
        await message.answer(
            f"Квиз завершен!\n\n"
            f"Финальный результат: {score}/{total}\n"
            f"Процент правильных: {percentage:.1f}%\n\n"
            f"Начать новый квиз: /quiz"
        )

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Помощь"""
    await message.answer(
        "Справка по командам:\n\n"
        "`/start` - Начало работы с ботом\n"
        "`/quiz` - Начать новый квиз\n"
        "`/progress` - Посмотреть свой прогресс\n"
        "`/help` - Показать эту справку\n\n"
        "Во время квиза выбирайте варианты ответов кнопками."
    )

@router.message()
async def handle_other_messages(message: types.Message):
    """Обработка всех остальных сообщений"""
    await message.answer(
        "Я понимаю только команды:\n"
        "• /quiz - начать квиз\n"
        "• /progress - прогресс\n"
        "• /help - помощь\n\n"
        "Используй /start для начала работы."
    )
