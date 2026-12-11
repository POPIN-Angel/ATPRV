import asyncio
import argparse

from collector import console_mode
from web_server import start_server
from crawler import run_crawler


async def main():

    parser = argparse.ArgumentParser(
        description="Практическая работа №9"
    )

    parser.add_argument(
        "--web",
        action="store_true",
        help="Запуск веб-интерфейса"
    )

    parser.add_argument(
        "--crawler",
        action="store_true",
        help="Запуск веб-краулера"
    )

    args = parser.parse_args()

    if args.web:
        await start_server()

    elif args.crawler:
        await run_crawler()

    else:
        await console_mode()


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nПрограмма остановлена.")
