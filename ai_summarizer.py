import os
import logging
import asyncio
from openai import AsyncOpenAI
import openai
from datetime import datetime

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты — редактор технологического медиа. Твоя задача — создавать ёмкие, 
информативные и интересные сводки новостей про искусственный интеллект 
для Telegram-канала. Пиши на русском языке. Используй эмодзи уместно. 
Форматируй текст в HTML-тегах для Telegram: <b>жирный текст</b>, <i>курсив</i>, <a href="http://url">Текст ссылки</a>. Не используй markdown!"""

USER_PROMPT_TEMPLATE = """Вот список новостей про ИИ за последние 48 часов:

{articles_text}

Создай сводку новостей для Telegram-поста в следующем формате:

🤖 <b>ИИ-ДАЙДЖЕСТ</b> | {date}

Краткое вступление (1-2 предложения о главном тренде дня)

📌 <b>ГЛАВНОЕ:</b>
— Выдели 3-5 самых важных новостей, каждую в 2-3 предложения
— После каждой новости ставь ссылку в формате: <a href="url">Читать →</a>

💡 <b>КОРОТКО:</b>
— 3-5 коротких новостей одной строкой каждая со ссылкой в виде HTML <a href="url">...</a>

🔮 <b>ВЫВОД ДНЯ:</b>
Одно предложение — главный инсайт или тренд из этих новостей

#ИИ #нейросети #технологии #AIдайджест"""

async def create_summary(articles):
    """
    Генерирует сводку новостей через OpenAI GPT-4o-mini (через Polza AI API).
    Возвращает готовый текст дайджеста.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://polza.ai/api/v1")
    if not api_key:
        logger.error("OPENAI_API_KEY is not set.")
        return None

    # Инициализация клиента под Polza AI или другой хостинг
    client = AsyncOpenAI(
        base_url=base_url,
        api_key=api_key,
    )

    articles_text = ""
    for i, art in enumerate(articles, 1):
        articles_text += f"[{i}] Заголовок: {art['title']}\n"
        articles_text += f"Описание: {art['description']}\n"
        articles_text += f"Источник: {art['source_name']} | Дата: {art['publishedAt']}\n"
        articles_text += f"URL: {art['url']}\n\n"

    current_date = datetime.now().strftime("%d.%m.%Y")
    user_prompt = USER_PROMPT_TEMPLATE.replace("{articles_text}", articles_text).replace("{date}", current_date)

    retries = 3
    for attempt in range(1, retries + 1):
        try:
            # Вызов модели через Polza AI (добавлен префикс openai/)
            response = await client.chat.completions.create(
                model="openai/gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except openai.RateLimitError:
            logger.warning(f"Polza AI Rate limit exceeded. Ждем 60 секунд... (Попытка {attempt}/{retries})")
            if attempt < retries:
                await asyncio.sleep(60)
            else:
                logger.error("Polza AI Rate limit exceeded too many times.")
                return None
        except Exception as e:
            logger.error(f"Polza AI exception: {e}")
            return None
    return None
