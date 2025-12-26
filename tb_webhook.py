import os
import json
import logging
from aiogram import Bot, Dispatcher, types

# Настраиваем логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Получаем токен бота
API_TOKEN = os.getenv("API_TOKEN", "6353924149:AAELVCpnt0U4P_6lW76dm8EaCrqy91--OSQ")

if not API_TOKEN:
    logger.error("API_TOKEN не задан в переменных окружения")
    raise ValueError("API_TOKEN не задан")

logger.info(f"Bot token loaded: {API_TOKEN[:10]}...")

# Инициализируем бота
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Импортируем обработчики
try:
    import handlers
    dp.include_router(handlers.router)
    logger.info("Handlers imported successfully")
except Exception as e:
    logger.error(f"Failed to import handlers: {e}")
    raise

async def process_event(event):
    """Обработка входящего события"""
    try:
        # Получаем тело запроса
        body = event.get('body', '{}')
        
        # Проверяем, если тело закодировано в base64
        if event.get('isBase64Encoded', False):
            import base64
            body = base64.b64decode(body).decode('utf-8')
        
        logger.info(f"Received body: {body[:100]}...")
        
        # Парсим JSON
        update_data = json.loads(body)
        
        # Создаем объект Update
        update = types.Update.model_validate(update_data, context={"bot": bot})
        
        # Обрабатываем update
        await dp.feed_update(bot, update)
        
        logger.info(f"Successfully processed update {update.update_id}")
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        logger.error(f"Raw body: {body[:500]}")
        raise
    except Exception as e:
        logger.error(f"Error in process_event: {e}")
        raise

async def webhook(event, context):
    """Основной обработчик для Yandex Cloud Functions"""
    
    if not event or not isinstance(event, dict):
        logger.warning("Received invalid or empty event object (not a dict or is None). Skipping processing.")
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Invalid event format'}),
            'headers': {
                'Content-Type': 'application/json'
            }
        }
        
    logger.info(f"Request method: {event.get('httpMethod')}")
    
    if event['httpMethod'] == 'POST':
        try:
            await process_event(event)
            return {
                'statusCode': 200,
                'body': json.dumps({'ok': True}),
                'headers': {
                    'Content-Type': 'application/json'
                }
            }
        except Exception as e:
            logger.error(f"Error processing webhook: {e}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': str(e)}),
                'headers': {
                    'Content-Type': 'application/json'
                }
            }
    
    # Для GET запросов возвращаем информацию
    if event['httpMethod'] == 'GET':
        return {
            'statusCode': 200,
            'body': json.dumps({
                'status': 'online',
                'service': 'telegram-quiz-bot',
                'endpoint': 'POST / - Telegram webhook'
            }),
            'headers': {
                'Content-Type': 'application/json'
            }
        }
    
    return {
        'statusCode': 405,
        'body': json.dumps({'error': 'Method not allowed'}),
        'headers': {
            'Content-Type': 'application/json'
        }
    }

# Для локального тестирования
if __name__ == "__main__":
    import asyncio
    
    async def test():
        # Тестовый запрос
        test_event = {
            'httpMethod': 'GET',
            'body': '{}'
        }
        
        result = await webhook(test_event, None)
        print(f"Test result: {result}")
    
    asyncio.run(test())