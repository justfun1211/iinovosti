import os
import logging
from dotenv import load_dotenv
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

from bot import NewsBot

# Настройка логирования
logging.basicConfig(
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Точка входа, запуск бота."""
    load_dotenv()
    
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        logger.error("TELEGRAM_BOT_TOKEN не задан в .env!")
        return

    # Инициализируем класс бота
    news_bot = NewsBot()

    async def post_init(app):
        """
        Функция, которая вызывается внутри event loop 
        после инициализации приложения, но до старта поллинга.
        """
        news_bot.set_app(app)

    # Создаем Application (убрана оптимизация для хоста с прокси)
    app = ApplicationBuilder().token(token).post_init(post_init).build()
    
    # Регистрируем команды и кнопки
    app.add_handler(CommandHandler("start", news_bot.start_cmd))
    app.add_handler(CommandHandler("digest", news_bot.digest_cmd))
    
    # Реакция на нажатие кнопки
    app.add_handler(MessageHandler(filters.Text(["📰 Получить свежие новости"]), news_bot.digest_cmd))

    # Запускаем бота (блокирующий вызов)
    logger.info("Запускаем бота (polling)...")
    app.run_polling()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем.")
