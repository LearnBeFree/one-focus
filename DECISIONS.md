# Decisions

| Дата | Домен | Решение | Почему | Ссылка |
|---|---|---|---|---|
| 2026-12-20 | Запуск на Windows | Друг запускает One Focus в Docker Desktop; база на Windows — в именованном томе через `docker-compose.windows.yml` + `.env.windows`; bat-файлов и нативного Python нет | Docker у друга уже есть и переносит приложение без изменений; SQLite WAL на примонтированной папке Windows ненадёжен (disk I/O error, повреждение базы) | `docker-compose.windows.yml`, `README.md` |
| 2026-12-20 | Репозиторий | Публичный GitHub-репозиторий `LearnBeFree/one-focus`; локальная папка `keep_focus_app` не переименовывается | Другу не нужны доступы и аккаунт; от имени папки зависит имя Docker-проекта | `README.md` |
| 2026-12-20 | Фавикон | SVG-мишень (синее кольцо, белая точка) инлайном в `index.html` через data URI | Одна строка, без нового роута и статики; `main.py` не трогаем | `app/templates/index.html` |
