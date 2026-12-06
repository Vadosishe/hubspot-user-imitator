# HubSpot Simulator — Полное руководство

## Оглавление
1. [Установка](#1-установка)
2. [Настройка Portal ID](#2-настройка-portal-id)
3. [Создание профиля (логин)](#3-создание-профиля-логин)
4. [Запуск через GUI](#4-запуск-через-gui)
5. [Запуск из командной строки](#5-запуск-из-командной-строки)
6. [Запись и воспроизведение макросов](#6-запись-и-воспроизведение-макросов)
7. [Визуальное тестирование](#7-визуальное-тестирование)
8. [Актуализация селекторов (подробный гайд)](#8-актуализация-селекторов)
9. [Отладка и логи](#9-отладка-и-логи)
10. [Архитектура проекта](#10-архитектура-проекта)

---

## 1. Установка

```powershell
cd hubspot_simulator

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
playwright install chromium
```

---

## 2. Настройка Portal ID

Откройте `config.py` и впишите ваш Portal ID:

```python
HUBSPOT_PORTAL_ID = "12345678"
```

**Как найти Portal ID:**
Зайдите в HubSpot → посмотрите URL:
```
https://app.hubspot.com/contacts/12345678/deals
                               ^^^^^^^^
```

---

## 3. Создание профиля (логин)

### Через GUI:
1. Запустите `python gui.py`
2. Нажмите кнопку **🔑 Логин**
3. Введите имя профиля (например `user_001`)
4. Авторизуйтесь в открывшемся браузере
5. Закройте браузер

### Через командную строку:
```powershell
python login_recorder.py user_001
```

---

## 4. Запуск через GUI

```powershell
python gui.py
```

### Вкладка «Управление»
- **Видимый браузер** — снимите галочку headless, чтобы видеть браузер
- **Запись видео** — сохраняет видео сессий в `videos/<профиль>/`
- **Скриншоты при ошибках** — автоматические скриншоты в `logs/`
- **Slow Motion** — замедляет действия для наблюдения
- **Циклический режим** — после завершения всех сессий ждёт 30–60 мин и запускает снова
- Выберите профили в списке → нажмите **▶ Запустить**

### Вкладка «Настройки»
Все параметры из `config.py` доступны в интерфейсе:
- Portal ID, лимит пользователей, время сессий
- Рабочие часы (симуляция работает только в указанное время)
- Задержки между стартами пользователей

### Вкладка «Мониторинг»
Лог-панель в реальном времени. Показывает действия всех пользователей.

---

## 5. Запуск из командной строки

```powershell
python runner.py
```

Runner автоматически использует планировщик рабочих часов и рандомные задержки.

---

## 6. Запись и воспроизведение макросов

### Запись

**Через GUI:** Выберите профиль → **⏺ Записать макрос** → введите имя → работайте в браузере → закройте окно.

**Через командную строку:**
```powershell
python macro_recorder.py user_001 мой_сценарий
```

Макрос сохранится в `macros/мой_сценарий.json`.

### Воспроизведение
Макросы автоматически воспроизводятся во время симуляции. Движок поведения с вероятностью ~5 % выбирает случайный макрос из папки `macros/`.

### Формат макроса (JSON)
```json
[
  {"action": "goto", "url": "https://app.hubspot.com/..."},
  {"action": "wait", "ms": 2000},
  {"action": "click", "selector": "#some-button", "x": 140, "y": 350},
  {"action": "type", "selector": "input#name", "text": "Иванов"}
]
```

Вы можете редактировать JSON вручную для тонкой настройки.

---

## 7. Визуальное тестирование

| Способ | Как включить |
|---|---|
| Видимый браузер | GUI → снять «headless» / или `config.HEADLESS = False` |
| Slow Motion | GUI → отметить «Slow Motion» и выставить мс |
| Запись видео | GUI → отметить «Запись видео» |
| Playwright Trace | Добавить `context.tracing.start()` в код (см. ниже) |

### Trace Viewer (продвинутый способ):

В `browser_utils.py` после создания контекста:
```python
await context.tracing.start(screenshots=True, snapshots=True)
```

В `user_session.py` перед `context.close()`:
```python
await context.tracing.stop(path=f"traces/{self.profile_name}.zip")
```

Просмотр:
```powershell
playwright show-trace traces/user_001.zip
```

---

## 8. Актуализация селекторов

Это **самый важный шаг** для работы симулятора. Селекторы в `utils/selectors.py` — это CSS-правила, по которым Playwright ищет нужные элементы на странице HubSpot.

### Пошаговая инструкция

#### Шаг 1: Откройте Chrome DevTools

1. Запустите `python login_recorder.py user_001`
2. Залогиньтесь в HubSpot
3. Нажмите **F12** (или `Ctrl+Shift+I`) для открытия DevTools
4. Перейдите на вкладку **Elements** (Элементы)

#### Шаг 2: Найдите нужный элемент

1. Нажмите кнопку **🔍 Select an element** (иконка курсора в левом верхнем углу DevTools)
2. Наведите курсор на нужный элемент на странице (например, строку таблицы со сделками)
3. Кликните — DevTools подсветит HTML-код этого элемента

#### Шаг 3: Определите селектор

Приоритет при выборе селекторов (от лучшего к худшему):

| Приоритет | Тип | Пример |
|---|---|---|
| 1 | `data-selenium-test` | `[data-selenium-test='deals-table-row']` |
| 2 | `data-test-id` | `[data-test-id='profile-header']` |
| 3 | `id` | `#my-element` |
| 4 | Уникальный `aria-label` | `[aria-label='Create deal']` |
| 5 | Устойчивый CSS-класс | `.deals-board-card` |
| ❌ | Динамический класс | `.css-abc123` — **НЕ ИСПОЛЬЗУЙТЕ** |

#### Шаг 4: Проверьте селектор

В DevTools на вкладке **Console** выполните:
```javascript
document.querySelectorAll('[data-selenium-test="deals-table-row"]')
```

Если вернулся `NodeList` с элементами — селектор рабочий.

#### Шаг 5: Обновите selectors.py

Откройте `utils/selectors.py` и замените нужную константу:

```python
# Было (placeholder):
DEALS_BOARD_CARD = ".board-item"

# Стало (реальный селектор):
DEALS_BOARD_CARD = "[data-selenium-test='deals-table-body'] tr"
```

#### Быстрый способ через Playwright Inspector

```powershell
# Запустить браузер в режиме отладки
PWDEBUG=1 python login_recorder.py user_001
```

Откроется Playwright Inspector — он показывает рекомендуемые селекторы при наведении на элементы.

---

## 9. Отладка и логи

### Файлы логов
```
logs/user_001.log       — лог сессии пользователя
logs/user_001_error_*.png — скриншоты при ошибках
logs/user_001_login_expired_*.png — скриншот при истечении сессии
```

### Типичные проблемы

| Проблема | Решение |
|---|---|
| `ModuleNotFoundError` | Запускайте из `hubspot_simulator/` |
| Браузер не открывается | `playwright install chromium` |
| Сессия сразу падает | Требуется re-login: `python login_recorder.py user_001` |
| Селекторы не работают | Обновите `selectors.py` (см. раздел 8) |
| GUI не запускается | `pip install tk` (обычно идёт с Python) |

---

## 10. Архитектура проекта

```
hubspot_simulator/
├── gui.py                  ← GUI-панель управления
├── runner.py               ← CLI-запуск через планировщик
├── login_recorder.py       ← Ручная авторизация профилей
├── scheduler.py            ← Рабочие часы и рандомизация стартов
├── macro_recorder.py       ← Запись макросов в браузере
├── macro_player.py         ← Воспроизведение макросов
├── behavior_engine.py      ← Вероятностный выбор действий
├── user_session.py         ← Жизненный цикл сессии
├── config.py               ← Все настройки
├── requirements.txt
│
├── actions/
│   ├── deals.py            ← Сделки
│   ├── contacts.py         ← Контакты
│   ├── companies.py        ← Компании
│   ├── notes.py            ← Заметки
│   ├── search.py           ← Глобальный поиск
│   ├── tasks.py            ← Задачи
│   └── macro.py            ← Воспроизведение макросов
│
├── utils/
│   ├── browser_utils.py    ← Управление Playwright
│   ├── human_behavior.py   ← Имитация поведения
│   └── selectors.py        ← CSS-селекторы
│
├── profiles/               ← Браузерные профили пользователей
├── macros/                 ← Записанные макросы (JSON)
├── videos/                 ← Записи видео сессий
└── logs/                   ← Логи и скриншоты ошибок
```
