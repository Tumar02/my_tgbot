import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command  
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from pathlib import Path

logging.basicConfig(level=logging.INFO)
API_TOKEN = '7687814658:AAHJTNPKGAWLXV5W4o9yvl9zC8K-RzMwaBo' 
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

QUIZ_DATA = [
    {
        'question': "Вопрос 1/10: Какое животное известно как 'Король джунглей'?",
        'image_path': 'media/lion1.jpg',
        'options': ["Слон", "Тигр", "Лев", "Обезьяна"],
        'correct_index': 2
    },
    {
        'question': "Вопрос 2/10: Столицей какой страны является Токио?",
        'image_path': 'media/japan2.webp',
        'options': ["Китай", "Южная Корея", "Япония", "Вьетнам"],
        'correct_index': 2
    },
    {
        'question': "Вопрос 3/10: Как называется самая высокая гора в мире?",
        'image_path': 'media/everest3.jpg',
        'options': ["Килиманджаро", "Эверест", "Монблан", "Аконкагуа"],
        'correct_index': 1
    },
    {
        'question': "Вопрос 4/10: Какой химический элемент обозначается символом 'Fe'?",
        'image_path': 'media/ferrum4.jpg',
        'options': ["Золото", "Серебро", "Железо", "Медь"],
        'correct_index': 2
    },
    {
        'question': "Вопрос 5/10: Сколько сторон у треугольника?",
        'image_path': 'media/triangle5.png',
        'options': ["Две", "Три", "Четыре", "Пять"],
        'correct_index': 1
    },
    {
        'question': "Вопрос 6/10: Какой континент является самым большим по площади?",
        'image_path': 'media/asia6.jpg',
        'options': ["Африка", "Европа", "Северная Америка", "Азия"],
        'correct_index': 3
    },
    {
        'question': "Вопрос 7/10: Что является основным источником энергии для Земли?",
        'image_path': 'media/sun7.jpg',
        'options': ["Луна", "Звезды", "Солнце", "Вулканы"],
        'correct_index': 2
    },
    {
        'question': "Вопрос 8/10: Кто написал 'Гамлета'?",
        'image_path': 'media/sh8.jpeg',
        'options': ["Пушкин", "Диккенс", "Шекспир", "Толстой"],
        'correct_index': 2
    },
    {
        'question': "Вопрос 9/10: Какого цвета небо в ясный день?",
        'image_path': 'media/blue9.jpg',
        'options': ["Зеленого", "Красного", "Синего", "Желтого"],
        'correct_index': 2
    },
    {
        'question': "Вопрос 10/10: Сколько минут в одном часе?",
        'image_path': 'media/time10.jpg',
        'options': ["30", "60", "90", "120"],
        'correct_index': 1
    },
]

user_states = {}


def get_quiz_keyboard(q_index: int) -> InlineKeyboardMarkup:
    question = QUIZ_DATA[q_index]
    buttons = []
    
    for i, option in enumerate(question['options']):
        callback_data = f"q_{q_index}_a_{i}"
        buttons.append(InlineKeyboardButton(text=option, callback_data=callback_data))
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn] for btn in buttons])
    return keyboard

async def send_question(chat_id: int, user_id: int):
    state = user_states[user_id]
    current_q = state['current_q']
    
    if current_q >= len(QUIZ_DATA):
        # Конец квиза
        await bot.send_message(
            chat_id, 
            f"Квиз завершен!\n\nВаш итоговый счет: {state['score']} из {len(QUIZ_DATA)}."
        )
        del user_states[user_id]
        return

    question_data = QUIZ_DATA[current_q]

    image_path = Path(question_data['image_path'])
    if not image_path.exists():
        logging.error(f"изображения не найден: {image_path}")
        await bot.send_message(
            chat_id, 
            f" Файл изображения **{question_data['image_path']}** не найден. Проверьте имена и папку `media/`."
        )
        return

    photo = FSInputFile(image_path)
    keyboard = get_quiz_keyboard(current_q)
    
    await bot.send_photo(
        chat_id, 
        photo, 
        caption=question_data['question'], 
        reply_markup=keyboard
    )



@dp.message(Command("start"))
async def start_quiz(message: types.Message):
  
    user_id = message.from_user.id
    user_states[user_id] = {'current_q': 0, 'score': 0}
    
    await message.answer(
        "👋Добро пожаловать в Квиз!\n\nЯ задам вам 10 вопросов с картинками и вариантами ответов. Удачи!"
    )
    
    await send_question(message.chat.id, user_id)


@dp.callback_query()
async def process_answer(callback_query: types.CallbackQuery):

    user_id = callback_query.from_user.id
    chat_id = callback_query.message.chat.id
    data = callback_query.data

    if not data.startswith("q_"):
        await callback_query.answer("Неправильная кнопка.")
        return
        
    if user_id not in user_states:
        await callback_query.message.answer("Квиз не активен. Начните заново с помощью команды /start.")
        await callback_query.answer()
        return

    try:
        data_parts = data.split('_')
        q_index = int(data_parts[1])
        selected_answer_index = int(data_parts[3])
    except Exception:
        logging.error(f"Неверный формат callback_data: {data}")
        await callback_query.answer("Ошибка обработки ответа.", show_alert=True)
        return

    state = user_states[user_id]

    if q_index != state['current_q']:
        await callback_query.answer("Вы уже ответили на этот вопрос.", show_alert=False)
        return
        
    question_data = QUIZ_DATA[q_index]
    correct_index = question_data['correct_index']

    is_correct = selected_answer_index == correct_index
    
    if is_correct:
        state['score'] += 1
        feedback = "Верно!"
    else:
        correct_option = question_data['options'][correct_index]
        feedback = f"Неверно. Правильный ответ: {correct_option}."

    await bot.edit_message_caption(
        chat_id=chat_id,
        message_id=callback_query.message.message_id,
        caption=f"{question_data['question']}\n\n---\n{feedback}\n\nВаш счет: {state['score']}",
        reply_markup=None 
    )

    state['current_q'] += 1
    
    await asyncio.sleep(1) 
    await send_question(chat_id, user_id)

    await callback_query.answer(f"Ваш ответ: {question_data['options'][selected_answer_index]}", show_alert=False)


async def main():
    logging.info("Бот запускается...")
 
    Path('media').mkdir(exist_ok=True)
    

    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Бот остановлен вручную.")
    except Exception as e:
        # Этот блок поймает ошибки подключения к Telegram (например, неверный токен)
        logging.error(f"Критическая ошибка при запуске: {type(e).__name__} - {e}")
        print("\nБот не запущен! Проверьте, что API_TOKEN верен и актуален, и что есть подключение к интернету.")

