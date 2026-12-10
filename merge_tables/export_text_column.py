"""Export one CSV column as a plain-text corpus."""

import argparse
import csv
from pathlib import Path
import re

WORD = re.compile(r"\w+")
SEPARATOR = "\n\n#####\n\n"


def export_text_column(source: Path, destination: Path, *, column: str, min_words: int = 1) -> int:
    if min_words < 1:
        raise ValueError("Минимальное число слов должно быть больше нуля.")
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or column not in reader.fieldnames:
            raise ValueError(f"В CSV нет столбца {column!r}.")
        count = 0
        with destination.open("x", encoding="utf-8") as output:
            for row in reader:
                text = (row[column] or "").strip()
                if len(WORD.findall(text)) < min_words:
                    continue
                if count:
                    output.write(SEPARATOR)
                output.write(text)
                count += 1
            if count:
                output.write("\n")
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Выгрузить столбец CSV в текстовый корпус.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--column", default="text")
    parser.add_argument("--min-words", type=int, default=1)
    args = parser.parse_args()
    try:
        count = export_text_column(args.input, args.output, column=args.column, min_words=args.min_words)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(f"Записано текстов: {count}")


if __name__ == "__main__":
    main()
