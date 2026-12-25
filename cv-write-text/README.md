# Common Voice — Write Text

Сбор хакасских предложений для озвучки в [Common Voice](https://commonvoice.mozilla.org/kjh/write).

## Сбор предложений

Из корня репозитория:

```bash
uv venv
uv pip install -r cv-write-text/requirements.txt
.venv/bin/python cv-write-text/collect_common_voice.py --out data/common_voice
```

Скрипт собирает предложения из корпусов Hugging Face, исключает дубликаты и строки из `adeshkin/kjh-asr-sents`. Базовый отбор учитывает алфавит, пунктуацию и длину в 3–15 слов. Для закрытых наборов задайте `HF_TOKEN` в окружении или в локальном `.env`.

- `--csv extra.csv` добавляет локальный CSV в UTF-8 со столбцом `kjh`. Для разделителя «точка с запятой» укажите `--delimiter ';'`.
- `--exclude data/previous/sentences.csv` исключает ранее собранные предложения. Оба параметра можно указать несколько раз.
- `--out` должен указывать на новый каталог. В нём появятся `sentences.csv` и файлы `batch_*.txt` с партиями до 1000 предложений.

[voice_quality.py](voice_quality.py) пока пропускает все собранные предложения. В `review.csv` записывается только заголовок. Задача по фильтрации описана в [TODO.md](../TODO.md).

## Другие скрипты

- [prepare_sentences_for_common_voice.py](prepare_sentences_for_common_voice.py) очищает локальные данные перед озвучкой.
- [main.py](main.py) добавляет предложения из TXT в `adeshkin/kjh-asr-sents` и публикует обновление. Требуется `WRITE_HF_TOKEN`.

В обоих скриптах проверьте пути к файлам перед запуском.

## Тесты

```bash
.venv/bin/python -m unittest discover -s cv-write-text
```
