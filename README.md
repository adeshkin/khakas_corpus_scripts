# Хакасские корпуса

Скрипты для сбора хакасских текстов и хакасско-русских пар, очистки таблиц и подготовки данных для перевода и озвучки.

## Быстрый старт

Из корня репозитория:

```bash
uv venv
uv pip install -r requirements.txt
```

Скачать датасеты автора с Hugging Face и проверить Parquet:

```bash
.venv/bin/python collect/download_all_hf_datasets.py --author adeshkin --output-dir data/hf
.venv/bin/python collect/check_parquet_files.py data/hf
```

Нормализовать столбцы `kjh` и `ru` в CSV:

```bash
.venv/bin/python nllb_preprocess/normalize_csv.py data/input.csv data/normalized.csv --columns kjh ru
```

Для закрытых датасетов Hugging Face настройте `HF_TOKEN` в окружении. Для публикации через скрипты в `collect/` явно укажите `--push`.

## Разделы

| Задача | Где искать |
| --- | --- |
| Собрать русские предложения для перевода на хакасский | [Core Grammar](coregrammar_dataset/README.md) |
| Собрать хакасские предложения для озвучки | [Common Voice](cv-write-text/README.md) |
| Нормализовать и подготовить корпуса для обучения | [NLLB](nllb_preprocess/README.md) |
| Перевести CSV с русского на хакасский через браузер | [Яндекс Переводчик](yandex_translate_plugin/README.md) |
| Скачать, выгрузить или опубликовать данные | [Hugging Face](collect/), [TIL Corpus](til_corpus/), [внешние наборы](external_datasets/) |
| Подготовить и проверить переводы | [SMOL](smol/), [Gatitos](gatitos_review/) |
| Обработать таблицы и тексты, собрать статистику | [merge_tables](merge_tables/), [prepare](prepare/), [clean](clean/), [analysis](analysis/) |

У части отдельных утилит пути заданы в коде. Проверьте их перед запуском.

## TODO

Организовать фильтрацию предложений по содержанию для Common Voice и Core Grammar. Критерии и проверка на примерах описаны как задачи в [TODO.md](TODO.md).

## Тесты

```bash
.venv/bin/python -m unittest discover -s tests
```

Команды для тестов Core Grammar и Common Voice приведены в их README. [Лицензия](LICENSE).
