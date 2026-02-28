import logging
import os
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ContextTypes
import news_fetcher
import ai_summarizer

logger = logging.getLogger(__name__)

class NewsBot:
    """
    Класс для управления логикой Telegram-бота.
    """
    def __init__(self):
        self.app = None

    def set_app(self, app):
        """Устанавливает ссылку на Application (бота)"""
        self.app = app

    async def start_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        text = (
            "Привет! Я ИИ-Дайджест бот 🤖\n\n"
            "Я собираю и пересказываю самые важные новости "
            "про искусственный интеллект.\n\n"
            "Вы можете нажать кнопку ниже, чтобы получить новости прямо сейчас:"
        )
        keyboard = [[KeyboardButton("📰 Получить свежие новости")]]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await update.message.reply_text(text, reply_markup=reply_markup)

    async def digest_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /digest и нажатия на кнопку — генерирует дайджест немедленно"""
        await update.message.reply_text("Собираю новости и генерирую дайджест. Пожалуйста, подождите...")
        try:
            articles = await news_fetcher.get_news()
            if len(articles) < 3:
                await update.message.reply_text("Новостей об ИИ за последние 48 часов слишком мало для дайджеста.")
                return

            summary = await ai_summarizer.create_summary(articles)
            if not summary:
                await update.message.reply_text("Произошла ошибка при генерации дайджеста.")
                return

            await update.message.reply_text(
                text=summary,
                parse_mode="Markdown",
                disable_web_page_preview=True
            )
            logger.info("Ручной дайджест успешно отправлен пользователю.")
            
        except Exception as e:
            logger.error(f"Ошибка в digest_cmd: {e}")
            await update.message.reply_text("Произошла ошибка при формировании дайджеста.")
