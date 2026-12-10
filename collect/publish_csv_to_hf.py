"""Publish a CSV to an explicitly chosen Hugging Face dataset and split."""

import argparse
from pathlib import Path

from datasets import Dataset
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description="Опубликовать CSV на Hugging Face.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--repo", required=True, metavar="OWNER/DATASET")
    parser.add_argument("--split", required=True)
    parser.add_argument("--push", action="store_true", help="Без этого флага публикации не будет")
    args = parser.parse_args()
    dataset = Dataset.from_pandas(pd.read_csv(args.input), preserve_index=False)
    print(f"{len(dataset)} строк → {args.repo} / {args.split}")
    if args.push:
        dataset.push_to_hub(args.repo, split=args.split)
    else:
        print("Проверка завершена. Ничего не опубликовано.")


if __name__ == "__main__":
    main()
