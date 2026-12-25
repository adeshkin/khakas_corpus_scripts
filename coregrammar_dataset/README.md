# Core Grammar

Собирает очередь русских предложений для ручного перевода на хакасский. Квоты по умолчанию составляют 75% для Tatoeba, 15% для Common Voice и 10% для MASSIVE ru-RU.

## Запуск

Из корня репозитория:

```bash
uv venv
uv pip install -r coregrammar_dataset/requirements.txt
.venv/bin/python coregrammar_dataset/prepare_coregrammar.py --total 1000 --seed 42 --output data/coregrammar_1000
```

`--total` принимает от 1 до 100000. Для каждого запуска укажите новый каталог `--output`.

- `--cache-dir PATH` задаёт каталог загрузок и очищенного кэша.
- `--offline` использует локальные источники и кэш.
- `--config PATH` переопределяет [квоты и параметры по умолчанию](config.default.yaml).
- `--strict-quotas` останавливает запуск при дефиците квоты источника. В обычном режиме скрипт добирает строки из доступных источников.

Скрипт проверяет длину, разметку и состав символов, размечает грамматические конструкции и исключает предложения, совпадающие с русскими строками параллельного корпуса, SMOL, FLORES+ и BOUQuET. Фильтрация по содержанию запланирована в [TODO.md](../TODO.md).

## Результат

- `sentences.csv` и `sentences.jsonl` содержат запрошенную выборку. `reserve.csv` содержит запас до 20%.
- `quota_report.csv`, `rejected.csv` и `near_duplicates.csv` показывают фактические квоты, отклонённые строки и близкие дубликаты.
- `manifest.json` содержит параметры запуска и ошибки чтения источников. Перед передачей выборки проверьте `blocklist_failures`. Для закрытых наборов настройте авторизацию Hugging Face.

## Тесты

```bash
.venv/bin/python -m unittest discover -s coregrammar_dataset/tests
```
