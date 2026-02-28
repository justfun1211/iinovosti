import os
import logging
import asyncio
import requests
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)

async def get_news(retries=3):
    """
    Получает новости об ИИ за последние 48 часов через NewsAPI.
    Возвращает список словарей со статьями.
    """
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        logger.error("NEWS_API_KEY is not set.")
        return []

    query = "artificial intelligence OR AI OR ChatGPT OR LLM OR OpenAI OR Anthropic OR Gemini"
    
    # Текущее время минус 48 часов в ISO 8601
    from_date = (datetime.now(timezone.utc) - timedelta(hours=48)).isoformat()
    
    url = "https://newsapi.org/v2/everything"
    
    for attempt in range(1, retries + 1):
        try:
            params = {
                "q": query,
                "language": "ru",
                "sortBy": "publishedAt",
                "from": from_date,
                "pageSize": 20,
                "apiKey": api_key
            }
            
            # Выполняем синхронный запрос в отдельном потоке, чтобы не блокировать event loop
            response = await asyncio.to_thread(requests.get, url, params=params, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"NewsAPI error (Attempt {attempt}/{retries}): {response.status_code} - {response.text}")
                if attempt < retries:
                    logger.info("Ждем 5 минут перед повтором...")
                    await asyncio.sleep(300)
                    continue
                return []
                
            data = response.json()
            articles = data.get("articles", [])
            
            # Если новостей мало, пробуем английский
            if len(articles) < 3:
                params["language"] = "en"
                response = await asyncio.to_thread(requests.get, url, params=params, timeout=10)
                if response.status_code == 200:
                    en_data = response.json()
                    articles.extend(en_data.get("articles", []))
            
            formatted_articles = []
            for item in articles:
                formatted_articles.append({
                    "title": item.get("title", ""),
                    "description": item.get("description", ""),
                    "url": item.get("url", ""),
                    "publishedAt": item.get("publishedAt", ""),
                    "source_name": item.get("source", {}).get("name", "")
                })
            
            return formatted_articles[:20]
            
        except Exception as e:
            logger.error(f"NewsAPI exception (Attempt {attempt}/{retries}): {e}")
            if attempt < retries:
                logger.info("Ждем 5 минут перед повтором...")
                await asyncio.sleep(300)
            else:
                return []
                
    return []
