# Перевод CSV через Яндекс Переводчик

Скрипт читает русский текст из столбца `ru` и сохраняет хакасский перевод в столбец `kjh`. Он управляет вкладкой Яндекс Переводчика через Chromium.

## Запуск

Из корня репозитория:

```bash
uv venv
uv pip install pandas requests websocket-client
chromium --remote-debugging-port=9222 --user-data-dir=/tmp/chromium-yandex
```

Если исполняемый файл называется `chromium-browser`, используйте его. В открытом окне проверьте, что работает перевод с русского на хакасский. [Яндекс Переводчик](https://translate.yandex.com/?source_lang=ru&target_lang=kjh)

Оставьте Chromium открытым и выполните в другом терминале:

```bash
.venv/bin/python yandex_translate_plugin/yandex_translate_csv_ru_kjh.py data/sentences.csv
```

Результат по умолчанию сохраняется в `data/sentences_kjh.csv`. Строки записываются по мере перевода.

| Параметр | Назначение |
| --- | --- |
| `--output PATH` | Другой путь для выходного CSV |
| `--column NAME` | Столбец с русским текстом |
| `--port PORT` | Порт отладки Chromium, по умолчанию 9222 |
| `--sleep SECONDS` | Пауза между строками, по умолчанию 0.5 секунды |
| `--limit N` | Обработать только первые N строк |
| `--resume` | Продолжить с первой строки, отсутствующей в выходном CSV |

Если скрипт не находит вкладки, проверьте порт и отдельный профиль Chromium. При пустых переводах проверьте вкладку на наличие капчи. Если изменилась вёрстка сайта, проверьте `INPUT_SELECTOR` и `OUTPUT_SELECTOR` в [скрипте](yandex_translate_csv_ru_kjh.py).
