import asyncio
import aiohttp
import aiofiles

import os
import re
import json
import hashlib

from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup


START_URL = "https://books.toscrape.com/"

MAX_DEPTH = 2
MAX_PAGES = 30
WORKERS = 5

semaphore = asyncio.Semaphore(5)

visited = set()
books = []

successful = 0
errors = 0
saved = 0


def get_filename(url):
    """Создание уникального имени файла из URL."""

    return hashlib.md5(url.encode()).hexdigest() + ".html"


def get_links(html, current_url):
    """Поиск внутренних ссылок на странице."""

    soup = BeautifulSoup(html, "html.parser")

    links = set()

    for tag in soup.find_all("a", href=True):

        link = urljoin(current_url, tag["href"])
        parsed = urlparse(link)

        # Оставляем только ссылки выбранного сайта
        if parsed.scheme not in ("http", "https"):
            continue

        if parsed.netloc != "books.toscrape.com":
            continue

        # Удаляем якоря
        link = parsed._replace(fragment="").geturl()

        links.add(link)

    return links


def get_books(html):
    """Извлечение информации о книгах."""

    soup = BeautifulSoup(html, "html.parser")

    result = []

    for book in soup.select("article.product_pod"):

        title_tag = book.select_one("h3 a")
        price_tag = book.select_one(".price_color")
        rating_tag = book.select_one(".star-rating")
        availability_tag = book.select_one(".availability")

        if title_tag is None:
            continue

        result.append({
            "title": title_tag.get("title", title_tag.text.strip()),
            "price": price_tag.text.strip() if price_tag else "Нет данных",
            "rating": rating_tag.get("class", ["", ""])[-1]
                if rating_tag else "Нет данных",
            "availability": availability_tag.text.strip()
                if availability_tag else "Нет данных"
        })

    return result


async def fetch_page(session, url):
    """Асинхронная загрузка страницы."""

    try:

        async with semaphore:

            async with session.get(url) as response:

                if response.status != 200:
                    raise ValueError(f"HTTP {response.status}")

                html = await response.text()

            # Небольшая задержка между запросами
            await asyncio.sleep(0.5)

            return html

    except asyncio.TimeoutError:
        print(f"Таймаут: {url}")

    except (aiohttp.ClientError, ValueError) as e:
        print(f"Ошибка загрузки {url}: {e}")

    return None


async def save_page(url, html):
    """Сохранение HTML через aiofiles."""

    global saved

    os.makedirs("results/crawler", exist_ok=True)

    filename = get_filename(url)

    path = os.path.join("results", "crawler", filename)

    async with aiofiles.open(path, "w", encoding="utf-8") as file:
        await file.write(html)

    saved += 1


async def worker(queue, session):
    """Рабочий процесс краулера."""

    global successful, errors

    while True:

        item = await queue.get()

        if item is None:
            queue.task_done()
            break

        url, depth = item

        try:

            html = await fetch_page(session, url)

            if html is None:
                errors += 1
                continue

            successful += 1

            print(f"Обработана страница: {url}")

            # Сохраняем HTML
            await save_page(url, html)

            # Собираем информацию о книгах
            books.extend(get_books(html))

            # Ищем ссылки, если глубина еще не достигнута
            if depth < MAX_DEPTH:

                links = get_links(html, url)

                for link in links:

                    if link not in visited and len(visited) < MAX_PAGES:

                        visited.add(link)

                        await queue.put((link, depth + 1))

        except Exception as e:
            errors += 1
            print(f"Ошибка обработки {url}: {e}")

        finally:
            queue.task_done()


async def run_crawler():
    """Основная функция краулера."""

    global visited, books
    global successful, errors, saved

    visited = set()
    books = []

    successful = 0
    errors = 0
    saved = 0

    os.makedirs("results/crawler", exist_ok=True)

    queue = asyncio.Queue()

    visited.add(START_URL)
    await queue.put((START_URL, 0))

    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(timeout=timeout) as session:

        tasks = []

        for i in range(WORKERS):
            task = asyncio.create_task(worker(queue, session))
            tasks.append(task)

        # Ждем окончания всех страниц
        await queue.join()

        # Останавливаем воркеров
        for i in range(WORKERS):
            await queue.put(None)

        await asyncio.gather(*tasks)

    # Сохраняем собранные книги в JSON
    os.makedirs("results", exist_ok=True)

    async with aiofiles.open(
        "results/books.json",
        "w",
        encoding="utf-8"
    ) as file:

        await file.write(
            json.dumps(books, ensure_ascii=False, indent=4)
        )

    print("\n" + "=" * 50)
    print("КРАУЛЕР ЗАВЕРШИЛ РАБОТУ")
    print("=" * 50)

    print(f"Запланировано страниц: {len(visited)}")
    print(f"Успешно обработано: {successful}")
    print(f"Сохранено HTML-файлов: {saved}")
    print(f"Ошибок: {errors}")
    print(f"Собрано книг: {len(books)}")

    print("Результаты находятся в папке results/")
