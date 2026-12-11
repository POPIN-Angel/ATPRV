import asyncio
import aiohttp
from datetime import datetime


# Список API, с которыми будем работать
APIS = {
    "Коты": "https://catfact.ninja/fact",
    "Погода": "https://api.open-meteo.com/v1/forecast?latitude=55.75&longitude=37.62&current_weather=true",
    "Валюта": "https://www.cbr-xml-daily.ru/daily_json.js",
    "Советы": "https://api.adviceslip.com/advice"
}


async def get_data(session, name, url):
    """Получение данных из одного API."""

    try:
        async with session.get(url) as response:

            if response.status != 200:
                raise ValueError(f"HTTP ошибка: {response.status}")

            data = await response.json(content_type=None)

            # Выбираем только нужную информацию
            if name == "Коты":
                result = data["fact"]

            elif name == "Погода":
                weather = data["current_weather"]
                result = (
                    f"Температура: {weather['temperature']} °C, "
                    f"скорость ветра: {weather['windspeed']} км/ч"
                )

            elif name == "Валюта":
                usd = data["Valute"]["USD"]
                eur = data["Valute"]["EUR"]
                result = (
                    f"Доллар: {usd['Value']} руб., "
                    f"Евро: {eur['Value']} руб."
                )

            elif name == "Советы":
                result = data["slip"]["advice"]

            else:
                result = str(data)

            return {
                "name": name,
                "time": datetime.now().strftime("%H:%M:%S"),
                "data": result,
                "error": None
            }

    except asyncio.TimeoutError:
        error = "Превышено время ожидания"

    except aiohttp.ClientError as e:
        error = f"Сетевая ошибка: {e}"

    except (ValueError, KeyError, TypeError) as e:
        error = f"Ошибка обработки данных: {e}"

    except Exception as e:
        error = f"Неожиданная ошибка: {e}"

    return {
        "name": name,
        "time": datetime.now().strftime("%H:%M:%S"),
        "data": None,
        "error": error
    }


async def collect_data():
    """Параллельный сбор данных со всех API."""

    timeout = aiohttp.ClientTimeout(total=8)

    async with aiohttp.ClientSession(timeout=timeout) as session:

        tasks = [
            get_data(session, name, url)
            for name, url in APIS.items()
        ]

        results = await asyncio.gather(*tasks)

    return results


def show_data(results):
    """Вывод результатов в консоль."""

    import os

    os.system("cls" if os.name == "nt" else "clear")

    print("=" * 60)
    print("       АСИНХРОННЫЙ СБОР ДАННЫХ")
    print("=" * 60)

    for item in results:
        print(f"\n[{item['name']}]")
        print(f"Время получения: {item['time']}")

        if item["error"]:
            print(f"Ошибка: {item['error']}")
        else:
            print(f"Результат: {item['data']}")

    print("\n" + "=" * 60)


async def console_mode():
    """Постоянное обновление данных в консоли."""

    print("Запущен сбор данных. Для остановки нажмите Ctrl+C.")

    while True:
        results = await collect_data()
        show_data(results)

        print("\nСледующее обновление через 10 секунд...")
        await asyncio.sleep(10)
