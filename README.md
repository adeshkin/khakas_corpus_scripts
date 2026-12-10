# Хакасские корпуса: сбор и подготовка данных

Скрипты для работы с хакасскими текстами и хакасско-русскими парами: скачать данные, проверить таблицы, нормализовать текст и подготовить материал для переводчиков.

## Быстрый старт

Из корня репозитория, с Python 3.10+ и uv:

```bash
uv venv
uv pip install -r requirements.txt -r coregrammar_dataset/requirements.txt
```

Все команды ниже запускаются из корня репозитория. Примеры используют локальный каталог data/; входные данные в Git не хранятся.

## Три основных сценария

**1. Скачать и проверить данные с Hugging Face.** Первая команда скачивает все доступные датасеты указанного автора. Вторая рекурсивно проверяет Parquet и показывает по одной случайной строке из непустых файлов.

```bash
.venv/bin/python collect/download_all_hf_datasets.py --author adeshkin --output-dir data/hf
.venv/bin/python collect/check_parquet_files.py data/hf
```

Для приватных датасетов настройте авторизацию Hugging Face или передайте токен через переменную окружения HF_TOKEN. Не добавляйте токен в Git.

**2. Нормализовать текст в CSV.** Укажите входной файл, новый выходной файл и названия столбцов. Например, для параллельного корпуса со столбцами kjh и ru:

```bash
.venv/bin/python nllb_preprocess/normalize_csv.py data/input.csv data/normalized.csv --columns kjh ru
```

Вход: CSV в UTF-8 с заголовком и запятой-разделителем. Команда нормализует Unicode и пунктуацию в выбранных столбцах, остальные значения оставляет как есть. Входной файл не меняется, существующий выходной файл не перезаписывается. Это только нормализация, без фильтрации и дедупликации. Остальные этапы описаны в [NLLB](nllb_preprocess/README.md).

**3. Подготовить русские предложения для перевода на хакасский.** Core Grammar собирает очередь предложений и сохраняет CSV, JSONL и отчёт по квотам:

```bash
.venv/bin/python coregrammar_dataset/prepare_coregrammar.py --total 1000 --seed 42 --output data/coregrammar_1000
```

Для первого запуска нужны источники или локальный кэш. Форматы, офлайн-режим и отчёты описаны в [инструкции Core Grammar](coregrammar_dataset/README.md).

## Другие задачи

- [SMOL](smol/) и [проверка Gatitos](gatitos_review/) — подготовка и проверка переводов конкретных наборов.
- [Обработка таблиц](merge_tables/), [подготовка данных](prepare/), [очистка](clean/) и [статистика](analysis/) — отдельные рабочие утилиты. У части из них пути задаются в файле; проверьте их перед запуском. Это не единый автоматический пайплайн.
- [Источники и инструменты](collect/) — загрузка и публикация датасетов, Common Voice; [TIL Corpus](til_corpus/) и [внешние наборы](external_datasets/) вынесены отдельно.
- [Разбиение PDF](pdf/split_pdf.py), [выгрузка текстов из CSV](merge_tables/export_text_column.py) и [частоты хакасских букв](analysis/count_khakas_characters.py) работают с файлами, указанными при запуске.
- Для одного сплита Hugging Face используйте [выгрузку в CSV](collect/export_hf_split_to_csv.py). [Публикация CSV](collect/publish_csv_to_hf.py) и [добавление новых строк к корпусу](collect/append_parallel_corpus_to_hf.py) требуют явного флага --push. Без него команды проверяют вход, но не публикуют.

Примеры утилит:

```bash
.venv/bin/python pdf/split_pdf.py data/book.pdf data/book-parts --pages-per-part 5
.venv/bin/python merge_tables/export_text_column.py data/input.csv data/khakas.txt --column kjh --min-words 3
.venv/bin/python analysis/count_khakas_characters.py data/khakas.txt
```

## Проверки

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m unittest discover -s coregrammar_dataset/tests -v
```

Оба набора тестов работают без сети. Лицензия: [LICENSE](LICENSE).
