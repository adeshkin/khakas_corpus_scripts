"""Add reviewed Khakas translations to the Russian Alpaca seed tasks."""

import argparse
import csv
import json
from html import escape
from pathlib import Path

from extract_instruction_segments import get_sents


DATA_DIR = Path(__file__).resolve().parent / "data"

# The reviewed CSV uses spreadsheet formatting for these source values.
CSV_SOURCE_VALUES = {
    ("instances_output", 115, 0, 0, "false"): "FALSE",
    ("instances_output", 120, 0, 0, "1e6"): "1.00E+06",
    ("instances_output", 121, 0, 0, "true"): "TRUE",
}


def translate(text, text_type, instruction_id, rows):
    paragraphs = [[] for _ in text.split("\n")]
    for ru, kind, task, paragraph, sentence in get_sents(
        text, text_type, instruction_id
    ):
        expected = (
            CSV_SOURCE_VALUES.get((kind, task, paragraph, sentence, ru), ru),
            kind,
            str(task),
            str(paragraph),
            str(sentence),
        )
        entry = next(rows, None)
        if entry is None:
            raise ValueError(f"Missing CSV row for {expected!r}")
        line_number, row = entry
        actual = tuple(
            row[column]
            for column in ("ru", "type", "instruction_id", "paragraph_id", "sent_id")
        )
        if actual != expected:
            raise ValueError(
                f"CSV row {line_number}: expected {expected!r}, got {actual!r}"
            )
        translation = row["kjh_fix"]
        if not translation or not translation.strip():
            raise ValueError(f"CSV row {line_number}: empty kjh_fix")
        paragraphs[paragraph].append(translation)

    return "\n".join(" ".join(paragraph) for paragraph in paragraphs)


def build_tasks(source_path, translations_path):
    tasks = []
    with (
        source_path.open(encoding="utf-8") as source,
        translations_path.open(encoding="utf-8-sig", newline="") as translations,
    ):
        rows = enumerate(csv.DictReader(translations), start=2)
        for instruction_id, line in enumerate(source):
            task = json.loads(line)
            task["kjh_instruction"] = translate(
                task["instruction"], "instruction", instruction_id, rows
            )
            task["kjh_instances"] = [
                {
                    field: translate(
                        instance[field], f"instances_{field}", instruction_id, rows
                    )
                    for field in ("input", "output")
                }
                for instance in task["instances"]
            ]
            tasks.append(task)

        extra = next(rows, None)
        if extra is not None:
            raise ValueError(f"Unused CSV rows starting at row {extra[0]}")

    return tasks


def render_pair(label, ru, kjh):
    ru_text = escape(ru) if ru.strip() else '<span class="empty">Пусто</span>'
    kjh_text = escape(kjh) if kjh.strip() else '<span class="empty">Пусто</span>'
    return f"""
    <section class="pair">
      <h3>{escape(label)}</h3>
      <div class="columns">
        <div><h4>Русский</h4><div class="text">{ru_text}</div></div>
        <div><h4>Хакасский</h4><div class="text" lang="kjh">{kjh_text}</div></div>
      </div>
    </section>
"""


def render_review(tasks):
    links = []
    cards = []
    for index, task in enumerate(tasks):
        anchor = f"task-{index}"
        title = escape(" · ".join(filter(None, (task["id"], task.get("name")))))
        links.append(f'<li><a href="#{anchor}">{title}</a></li>')
        pairs = [render_pair("Инструкция", task["instruction"], task["kjh_instruction"])]
        instances = task["instances"]
        for number, (ru, kjh) in enumerate(
            zip(instances, task["kjh_instances"], strict=True), start=1
        ):
            suffix = f" · Пример {number}" if len(instances) > 1 else ""
            pairs.append(render_pair(f"Вход{suffix}", ru["input"], kjh["input"]))
            pairs.append(render_pair(f"Ответ{suffix}", ru["output"], kjh["output"]))
        cards.append(f"""
  <article id="{anchor}">
    <header><h2>{title}</h2><a href="#index">К списку заданий</a></header>
    {''.join(pairs)}
  </article>
""")

    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Проверка переводов Alpaca</title>
  <style>
    * {{ box-sizing: border-box }}
    body {{ margin: 0; background: #f3f5f7; color: #172437; font: 16px/1.55 system-ui, sans-serif }}
    main {{ max-width: 1320px; margin: auto; padding: 1.25rem }}
    h1, h2, h3, h4 {{ margin: 0 }}
    h2 {{ font-size: 1.15rem; overflow-wrap: anywhere }}
    h3, h4 {{ font-size: .9rem }}
    a {{ color: #174e91 }}
    details, article {{ background: white; border: 1px solid #d5dde5; border-radius: .65rem;
      padding: 1rem; margin-block: 1rem }}
    summary {{ cursor: pointer; font-weight: 600 }}
    nav ul {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr));
      gap: .25rem 1rem; padding-inline-start: 1.25rem; overflow-wrap: anywhere }}
    article:target {{ border-color: #174e91 }}
    article header {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: .25rem 1rem }}
    .pair {{ margin-top: 1rem }}
    .columns {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .75rem; margin-top: .35rem }}
    .columns > div {{ padding: .75rem; border-radius: .4rem; background: #f2f5fa }}
    .columns > div + div {{ background: #edf7f1 }}
    .text {{ white-space: pre-wrap; overflow-wrap: anywhere; margin-top: .35rem }}
    .empty {{ color: #4f5e6e; font-style: italic }}
    @media (max-width: 600px) {{ .columns {{ grid-template-columns: 1fr }} }}
  </style>
</head>
<body>
<main>
  <h1>Проверка переводов Alpaca</h1>
  <details id="index" open>
    <summary>Список заданий ({len(tasks)})</summary>
    <nav aria-label="Задания"><ul>{''.join(links)}</ul></nav>
  </details>
  {''.join(cards)}
</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", type=Path, default=DATA_DIR / "ru_alpaca_seed_tasks.jsonl"
    )
    parser.add_argument(
        "--translations",
        type=Path,
        default=DATA_DIR / "ru_alpaca_seed_tasks_splitted_kjh_fix - 1.csv",
    )
    parser.add_argument(
        "--output", type=Path, default=DATA_DIR / "ru_alpaca_seed_tasks_kjh.jsonl"
    )
    args = parser.parse_args()
    html_path = args.output.with_suffix(".html")
    paths = (args.source, args.translations, args.output, html_path)
    if len({path.resolve() for path in paths}) != len(paths):
        parser.error("Source, translations and both outputs must be distinct files")

    tasks = build_tasks(args.source, args.translations)
    review = render_review(tasks)
    with args.output.open("w", encoding="utf-8") as output:
        for task in tasks:
            output.write(json.dumps(task, ensure_ascii=False) + "\n")
    html_path.write_text(review, encoding="utf-8")


if __name__ == "__main__":
    main()
