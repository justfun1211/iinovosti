# AI News Bot 🤖

Этот Telegram-бот автоматически собирает актуальные новости об искусственном интеллекте за последние 48 часов и формирует ёмкий дайджест с помощью нейросетей (GPT-4o-mini через Polza AI API).

## Требования

- Python 3.9+
- Токен Telegram бота (от @BotFather)
- API ключ NewsAPI ([newsapi.org](https://newsapi.org/))
- API ключ OpenAI (или Polza AI для работы с GPT-4o-mini)

## Установка и запуск

1. Склонируйте репозиторий:
```bash
git clone https://github.com/justfun1211/iinovosti.git
cd iinovosti
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Настройте переменные окружения:
Скопируйте файл `.env.example` в `.env` и заполните своими данными:
```bash
cp .env.example .env
```
В файле `.env` укажите:
- `TELEGRAM_BOT_TOKEN`: ваш токен Telegram
- `NEWS_API_KEY`: ваш ключ NewsAPI
- `OPENAI_API_KEY`: ваш ключ OpenAI / Polza AI

4. Запустите бота:
```bash
python main.py
```

## Размещение (Хостинг) на Google Cloud Platform

Проект готов к деплою на бесплатный сервер Google Cloud Compute Engine (e2-micro). Для фоновой работы на сервере используйте `tmux` или `screen`.
