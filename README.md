# One Focus

One Focus — личный фокус: одно главное дело на день, неделю, месяц и год.
Приложение работает локально в браузере. Записи хранятся только на вашем компьютере.
Адрес приложения: `http://127.0.0.1:8087`.

## Установка (один раз)

### 1. Установите Docker Desktop

Откройте страницу https://www.docker.com/products/docker-desktop/ и нажмите кнопку «Download for Windows – AMD64».
Запустите скачанный установщик. Оставьте галочку «Use WSL 2 instead of Hyper-V».
Windows может попросить перезагрузку или разрешение установить WSL — согласитесь.
Установка занимает несколько минут.

### 2. Запустите Docker Desktop

Откройте Docker Desktop из меню «Пуск». Примите условия соглашения (Accept).
Вход в аккаунт Docker не обязателен — можно пропустить (Skip / Continue without signing in).
Дождитесь, пока внизу слева появится зелёная надпись «Engine running».

### 3. Включите автозапуск

Settings (шестерёнка) → General → поставьте галочку «Start Docker Desktop when you sign in to your computer» → «Apply & restart».
Тогда после включения компьютера Docker будет запускаться сам.

### 4. Скачайте и запустите приложение

Откройте терминал: нажмите Win, наберите `cmd`, Enter. Вставьте построчно четыре команды:

```
git clone https://github.com/LearnBeFree/one-focus.git
cd one-focus
copy .env.windows .env
docker compose up -d --build
```

Последняя команда первый раз идёт 1–3 минуты: скачивает и собирает приложение.
Признак успеха — в конце зелёная строка вида «Container one-focus Started» (или «Created»/«Started»).
Если посыпались красные ошибки — см. раздел «Если что-то не работает».

### 5. Откройте приложение

Откройте в браузере `http://127.0.0.1:8087` и добавьте страницу в закладки.
Совет (необязательно): в меню браузера (⋮) → «Приложения» → «Установить сайт как приложение».
Появится отдельное окно с иконкой в панели задач.

## Как пользоваться

- Пока Docker Desktop запущен, приложение доступно по адресу `http://127.0.0.1:8087`.
- После перезагрузки компьютера Docker Desktop запускается сам (если включён шаг 3), и приложение поднимается само.
- Остановить или запустить вручную: Docker Desktop → Containers → `one-focus` → кнопки Stop / Start.
- Для отображения страницы нужен интернет: оформление и скрипты подгружаются из интернета.

## Где данные и резервная копия

Записи хранятся внутри Docker, в томе `one-focus_one_focus_data`, а не в папке с программой.
Сделать копию всех записей: в папке `one-focus` выполните

```
docker cp one-focus:/app/data/focus.db focus-backup.db
```

Рядом в папке появится файл `focus-backup.db` — это копия всех записей. Её можно сохранить на флешку или в облако.
Как восстановить из копии — спросите автора.
Важно: не нажимайте в Docker Desktop кнопки очистки и сброса данных (Clean / Purge data, Reset to factory defaults) — они удаляют все записи.

## Обновление

В папке `one-focus` выполните:

```
git pull
docker compose up -d --build
```

Записи сохраняются.

## Если что-то не работает

- «docker» не является внутренней или внешней командой (или `docker: command not found`) → Docker Desktop не установлен или не запущен. Откройте Docker Desktop, дождитесь «Engine running» и повторите команду.
- `Cannot connect to the Docker daemon` или `error during connect` → Docker Desktop ещё запускается. Подождите и повторите.
- Страница не открывается → Docker Desktop → Containers: у `one-focus` должно быть зелёное «Running». Если нет — нажмите Start.
- В терминале ошибки про `database is locked` или `disk I/O error` → проверьте, что в папке `one-focus` есть файл `.env`. Выполните `copy .env.windows .env` и снова `docker compose up -d --build`.
- Ошибка про порт 8087 (`port is already allocated`) → перезагрузите компьютер; если не помогло — напишите автору.
- Windows спрашивает про брандмауэр → нажмите «Разрешить доступ».
- Ничего не помогло → пришлите автору скриншот окна терминала (Win+Shift+S).

## Linux / macOS

- Linux: в папке репозитория выполните `docker compose up -d --build`, откройте `http://127.0.0.1:8087`. База лежит в папке `./data/focus.db`.
- macOS с Docker Desktop: как на Windows, только вместо `copy` команда `cp .env.windows .env`, затем `docker compose up -d --build`.