# fastapi-todo

ToDo-сервис, который реализует CRUD-операции для списка задач с хранением данных в SQLite на базе FastAPI.

## Локальный запуск

Из корневой папки репозитория выполните:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Интерактивная документация доступна по адресу `http://localhost:8000/docs`. Локальная база данных создаётся в `./data/todo.db`.

## Запуск в Docker

В командах замените `<dockerhub-login>` на логин Docker Hub.

```bash
docker volume create todo_data
docker build -t <dockerhub-login>/todo-service:latest .
docker run -d --name todo-service -p 8000:80 -v todo_data:/app/data <dockerhub-login>/todo-service:latest
```

Документация контейнера: `http://localhost:8000/docs`. SQLite-файл находится в `/app/data/todo.db`; том `todo_data` сохраняет его при перезапуске контейнера.

## Эндпоинты

- `POST /items` — создать задачу. Обязательное поле: `title`; `description` необязателен, `completed` по умолчанию равен `false`.
- `GET /items` — получить все задачи.
- `GET /items/{item_id}` — получить задачу по ID.
- `PUT /items/{item_id}` — полностью заменить задачу. `title` обязателен; если `description` не передан, он становится `null`, если `completed` не передан — `false`.
- `DELETE /items/{item_id}` — удалить задачу.

Создать задачу и получить список:

```bash
curl -X POST http://localhost:8000/items -H 'Content-Type: application/json' -d '{"title":"Подготовить проект","description":"FastAPI и Docker"}'
curl http://localhost:8000/items
```

Полностью заменить задачу с ID 1:

```bash
curl -X PUT http://localhost:8000/items/1 -H 'Content-Type: application/json' -d '{"title":"Новое название","description":"Новое описание","completed":false}'
```
