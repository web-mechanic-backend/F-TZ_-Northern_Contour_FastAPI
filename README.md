# Document Center API

Запуск (local):

1. Клонировать/скопировать проект
2. Создать виртуальное окружение:
   python -m venv .venv
   .venv\Scripts\activate      # windows
3. Установить зависимости:
   pip install -r requirements.txt
4. Создать .env на основе .env.example и задать JWT_SECRET и другие переменные.
5. Инициализировать БД и создать первого admin:
   python -m app.management.seed_admin --email [email protected] --password secret123
   (альтернатива: при пустой БД /auth/register разрешит создать первого admin)
6. Запустить сервер:
   uvicorn app.main:app --reload

Swagger: http://127.0.0.1:8000/docs

Примеры curl:

# Login (form)
curl -X POST "http://127.0.0.1:8000/auth/login" -H "Content-Type: application/x-www-form-urlencoded" -d "[email protected]&password=secret123"

# Use token:
curl -H "Authorization: Bearer <TOKEN>" http://127.0.0.1:8000/auth/me

# Create project (admin or manager)
curl -X POST "http://127.0.0.1:8000/projects" -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" -d '{"title":"Project 1","description":"desc"}'

# Grant access (admin or owner)
curl -X POST "http://127.0.0.1:8000/projects/1/access/grant" -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" -d '{"user_id":2,"permission":"editor"}'

# Create document (editor)
curl -X POST "http://127.0.0.1:8000/projects/1/documents" -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" -d '{"title":"Doc 1","content":"Hello"}'

# Update document (creates new version when content changed)
curl -X PATCH "http://127.0.0.1:8000/documents/1" -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" -d '{"content":"Updated"}'

# Publish document
curl -X POST "http://127.0.0.1:8000/documents/1/publish" -H "Authorization: Bearer <TOKEN>"

# List versions
curl -H "Authorization: Bearer <TOKEN>" "http://127.0.0.1:8000/documents/1/versions"

# Audit (admin)
curl -H "Authorization: Bearer <ADMIN_TOKEN>" "http://127.0.0.1:8000/audit?limit=50"