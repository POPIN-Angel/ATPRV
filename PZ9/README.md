# Практическая работа №9

Асинхронное программирование на Python с использованием `asyncio`, `aiohttp` и `aiofiles`.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python main.py           # сбор данных в консоли
python main.py --web     # веб-интерфейс: http://127.0.0.1:8765
python main.py --crawler # асинхронный веб-краулер
```

Краулер собирает данные с Books to Scrape и сохраняет JSON в `results/books.json`, а HTML-страницы — в `results/crawler/`.
