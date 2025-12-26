import os
import logging

logger = logging.getLogger(__name__)

# Данные квиза (обязательно должна быть переменная quiz_data)
quiz_data = [
    {
        'question': 'Что такое Python?',
        'options': ['Язык программирования', 'Тип данных', 'Музыкальный инструмент', 'Змея на английском'],
        'correct_option': 0
    },
    {
        'question': 'Какой тип данных используется для хранения целых чисел?',
        'options': ['int', 'float', 'str', 'natural'],
        'correct_option': 0
    },
    {
        'question': 'Каким символом обозначается комментарий в Python?',
        'options': ['//', '#', '--', '/*'],
        'correct_option': 1
    },
    {
        'question': 'Какой метод используется для добавления элемента в конец списка?',
        'options': ['add()', 'insert()', 'append()', 'push()'],
        'correct_option': 2
    },
    {
        'question': 'Что выведет print(type(5.0))?',
        'options': ['<class "int">', '<class "float">', '<class "double">', '<class "decimal">'],
        'correct_option': 1
    },
    {
        'question': 'Какой оператор используется для возведения в степень?',
        'options': ['^', '**', '^^', 'pow()'],
        'correct_option': 1
    },
    {
        'question': 'Что такое PEP 8?',
        'options': ['Библиотека для работы с базами данных', 'Руководство по стилю кода Python', 'Протокол передачи файлов', 'Виртуальное окружение'],
        'correct_option': 1
    },
    {
        'question': 'Какой из этих типов данных является изменяемым (mutable)?',
        'options': ['tuple', 'str', 'int', 'list'],
        'correct_option': 3
    },
    {
        'question': 'Что делает функция range(5)?',
        'options': ['Создает список [0,1,2,3,4]', 'Генерирует числа от 0 до 4', 'Возвращает случайное число до 5', 'Создает диапазон от 1 до 5'],
        'correct_option': 1
    },
    {
        'question': 'Как получить количество элементов в списке my_list?',
        'options': ['my_list.count()', 'len(my_list)', 'size(my_list)', 'my_list.length()'],
        'correct_option': 1
    },
]

# Временное хранилище прогресса пользователей
user_states = {}

def get_user_state(user_id):
    """Получить состояние пользователя"""
    if user_id not in user_states:
        user_states[user_id] = {'current_question': 0, 'score': 0}
    return user_states[user_id]

def reset_user_state(user_id):
    """Сбросить состояние пользователя"""
    user_states[user_id] = {'current_question': 0, 'score': 0}
    return user_states[user_id]

def update_user_score(user_id, is_correct):
    """Обновить счет пользователя"""
    state = get_user_state(user_id)
    if is_correct:
        state['score'] += 1
    state['current_question'] += 1
    return state