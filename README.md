# Блогикум

Проект блога на Django.

## Запуск

Требуется Python 3.12.

```bash
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py runserver
```

Запуск тестов:

```bash
python -m pytest
```
