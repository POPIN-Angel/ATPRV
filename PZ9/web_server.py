from aiohttp import web
import aiofiles

from collector import collect_data


# HTML-страница
HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Сбор данных API</title>

    <style>
        body {
            font-family: Arial;
            background: #eeeeee;
            padding: 30px;
        }

        h1 {
            text-align: center;
        }

        .item {
            background: white;
            padding: 20px;
            margin: 15px auto;
            max-width: 700px;
            border-radius: 8px;
        }

        .error {
            color: red;
        }

        .time {
            color: gray;
        }
    </style>
</head>

<body>

<h1>Асинхронный сбор данных</h1>
<p style="text-align:center">
    Обновление каждые 10 секунд
</p>

<div id="data">Загрузка данных...</div>

<script>

async function updateData() {

    try {

        const response = await fetch('/api/data');
        const result = await response.json();

        let html = '';

        result.forEach(item => {

            html += `
                <div class="item">

                    <h2>${item.name}</h2>

                    <p class="time">
                        Время: ${item.time}
                    </p>

                    <p class="${item.error ? 'error' : ''}">
                        ${item.error || item.data}
                    </p>

                </div>
            `;

        });

        document.getElementById('data').innerHTML = html;

    } catch (error) {

        document.getElementById('data').innerHTML =
            'Ошибка получения данных: ' + error;

    }

}

updateData();

setInterval(updateData, 10000);

</script>

</body>
</html>
"""


async def index(request):
    """Главная страница."""

    return web.Response(
        text=HTML,
        content_type="text/html"
    )


async def api_data(request):
    """Передача собранных данных в браузер."""

    results = await collect_data()

    return web.json_response(results)


async def start_server():
    """Запуск веб-сервера."""

    app = web.Application()

    app.router.add_get("/", index)
    app.router.add_get("/api/data", api_data)

    print("Веб-сервер запущен!")
    print("Откройте: http://127.0.0.1:8765")

    await web._run_app(app, host="127.0.0.1", port=8765)
