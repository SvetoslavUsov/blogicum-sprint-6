# Блогикум — проект шестого спринта

Учебный проект на Django 5.1.1. В нём есть публикации с изображениями, категории, профили пользователей, регистрация и вход, комментарии, пагинация и страницы ошибок.

## Запуск

Нужен Python 3.12. Из корня проекта выполните:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe blogicum\manage.py migrate
.\.venv\Scripts\python.exe blogicum\manage.py runserver
```

Сайт откроется по адресу http://127.0.0.1:8000/ . Для просмотра примеров публикаций перед запуском можно загрузить учебные данные:

```powershell
.\.venv\Scripts\python.exe blogicum\manage.py loaddata db.json
```

Локальная база `db.sqlite3` и окружение `.venv` в репозиторий не входят.

## Проверка

```powershell
.\.venv\Scripts\python.exe blogicum\manage.py check
.\.venv\Scripts\python.exe -m pytest
```

Код приложения расположен в `blogicum/blog/`, шаблоны — в `blogicum/templates/`. Тесты находятся в `tests/`.
