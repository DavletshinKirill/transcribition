# Transcribition

Приложение для автоматической транскрибации аудиофайлов с использованием OpenAI Whisper.

## Возможности

- Транскрибация аудиофайлов.
- Распознавание речи на разных языках.
- Выбор модели Whisper.
- Обработка аудиофайлов с помощью FFmpeg.
- Графический интерфейс на Tkinter.
- Drag & Drop аудиофайлов (если поддерживается текущей конфигурацией приложения).

## Технологии

- Python 3.11
- OpenAI Whisper
- PyTorch
- Tkinter
- FFmpeg
- TkinterDnD2
- PyInstaller

## Требования

Для работы приложения необходимы:

1. Windows 10/11.
2. Python 3.11 (для запуска из исходного кода).
3. FFmpeg.
4. Интернет для первоначальной загрузки модели Whisper.

## Установка

### 1. Клонирование репозитория

```bash
git clone https://github.com/DavletshinKirill/transcribition.git
cd transcribition
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
```

### 3. Активация окружения

```bat
venv\Scripts\activate
```

### 4. Установка зависимостей

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Установка FFmpeg

Скачать FFmpeg:

https://www.gyan.dev/ffmpeg/builds/

Добавить папку `bin` FFmpeg в системную переменную `PATH`.

Проверить установку:

```bash
ffmpeg -version
```

## Запуск приложения

```bash
python main.py
```

## Сборка Windows EXE

Для создания исполняемого файла используется PyInstaller.

### Сборка в режиме One Directory

```bash
pyinstaller --noconfirm --clean --onedir --windowed --name Transcribition main.py
```

Результат:

```text
dist/
└── Transcribition/
    ├── Transcribition.exe
    └── ...
```

### Сборка в режиме One File

```bash
pyinstaller --noconfirm --clean --onefile --windowed --name Transcribition main.py
```

Результат:

```text
dist/
└── Transcribition.exe
```

**Важно:** FFmpeg должен быть доступен приложению на компьютере пользователя. Модель Whisper загружается отдельно при первом запуске, если она ещё отсутствует.

## Используемые модели Whisper

Whisper поддерживает несколько моделей с различным соотношением скорости и точности:

| Модель | Размер | Особенности |
|---|---|---|
| tiny | ~39 MB | Максимальная скорость |
| base | ~74 MB | Быстрая |
| small | ~244 MB | Баланс скорости и качества |
| medium | ~769 MB | Более высокая точность |
| large | ~1550 MB | Максимальное качество |

Размеры указаны приблизительно.

## Структура проекта

```text
transcribition/
├── main.py
├── ui.py
├── requirements.txt
├── README.md
├── .gitignore
└── ...
```

## Зависимости

Основные зависимости проекта находятся в `requirements.txt`.

Для распознавания речи используется OpenAI Whisper и PyTorch.

## Лицензия

Условия использования и распространения определяются лицензиями проекта и используемых сторонних библиотек.

---

**GitHub:** https://github.com/DavletshinKirill/transcribition