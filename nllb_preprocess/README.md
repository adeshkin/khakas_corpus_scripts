# Подготовка корпусов для NLLB

## Нормализация CSV

Из корня репозитория после [установки зависимостей](../README.md#быстрый-старт):

```bash
.venv/bin/python nllb_preprocess/normalize_csv.py data/input.csv data/normalized.csv --columns kjh ru
```

Входной CSV должен быть в UTF-8, с заголовком и запятой в качестве разделителя. Команда нормализует Unicode и пунктуацию в указанных столбцах, сохраняет остальные значения и требует новый выходной путь.

## Подготовка обучающих данных

Этапы запускаются отдельно. В исторических скриптах проверьте пути и имена столбцов в коде.

| Этап | Скрипт |
| --- | --- |
| Разбить хакасские TXT на предложения и собрать короткие фрагменты | [split_training_sentences.py](split_training_sentences.py) |
| Исправить смешение кириллицы и латиницы, привести варианты букв к стандартным | [Параллельные данные](fix_parallel_characters.py), [одноязычные данные](fix_monolingual_characters.py) |
| Отобрать строки по длине, источнику и составу символов | [filter_corpus_rows.py](filter_corpus_rows.py) |
| Нормализовать исходные таблицы | [normalize_source_tables.py](normalize_source_tables.py) |
| Удалить точные и близкие дубликаты | [deduplicate_corpus.py](deduplicate_corpus.py) |
| Подготовить итоговые CSV со столбцами `kjh`, `ru`, `source`, `file` | [finalize_training_csv.py](finalize_training_csv.py) |

Для ручной проверки используйте [статистику символов](inspect_corpus_characters.py) и [случайную выборку строк](sample_training_rows.py).

## TODO

Улучшить очистку и дедупликацию. Проверить fastText для определения языка и LaBSE для оценки соответствия хакасско-русских пар.
