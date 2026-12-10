"""Normalize selected text columns without overwriting existing files."""

import argparse
import csv
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

if __package__:
    from .normalization import make_normalizer, normalize_text
else:
    from normalization import make_normalizer, normalize_text


def normalize_csv(source, destination, columns):
    normalizer = make_normalizer()
    temp_path = None
    try:
        if destination.exists():
            raise FileExistsError(f"Файл уже существует: {destination}")
        with source.open(encoding="utf-8-sig", newline="") as input_file:
            reader = csv.reader(input_file, strict=True)
            header = next(reader, None)
            if not header or len(header) != len(set(header)):
                raise ValueError("CSV должен начинаться с уникальных названий столбцов.")
            missing = set(columns) - set(header)
            if missing:
                raise ValueError(f"Нет столбцов: {', '.join(sorted(missing))}")
            indexes = [header.index(column) for column in dict.fromkeys(columns)]
            with NamedTemporaryFile(
                dir=destination.parent, mode="w", encoding="utf-8", newline="",
                prefix=".normalize-", delete=False,
            ) as output_file:
                temp_path = Path(output_file.name)
                writer = csv.writer(output_file)
                writer.writerow(header)
                for row in reader:
                    if not row:
                        continue
                    if len(row) != len(header):
                        raise ValueError(f"Неверное число полей в строке {reader.line_num}.")
                    for index in indexes:
                        row[index] = normalize_text(row[index], normalizer)
                    writer.writerow(row)
        # Publish only a complete file, without replacing an existing path.
        os.link(temp_path, destination)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Нормализовать текстовые столбцы CSV.")
    parser.add_argument("source", type=Path, help="Входной CSV (UTF-8, разделитель — запятая)")
    parser.add_argument("destination", type=Path, help="Новый выходной CSV")
    parser.add_argument("--columns", nargs="+", required=True, help="Названия столбцов")
    args = parser.parse_args(argv)
    try:
        normalize_csv(args.source, args.destination, args.columns)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
