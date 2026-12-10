"""Export a single Hugging Face dataset split to CSV."""

import argparse
from pathlib import Path

from datasets import load_dataset


def main():
    parser = argparse.ArgumentParser(description="Выгрузить один сплит Hugging Face в CSV.")
    parser.add_argument("repo", metavar="OWNER/DATASET")
    parser.add_argument("output", type=Path)
    parser.add_argument("--config")
    parser.add_argument("--split", default="train")
    parser.add_argument("--columns", nargs="+")
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"Файл уже существует: {args.output}")

    dataset = load_dataset(args.repo, args.config, split=args.split)
    if args.columns:
        missing = set(args.columns) - set(dataset.column_names)
        if missing:
            parser.error(f"Нет столбцов: {', '.join(sorted(missing))}")
        dataset = dataset.select_columns(args.columns)
    dataset.to_pandas().to_csv(args.output, index=False, mode="x")


if __name__ == "__main__":
    main()
