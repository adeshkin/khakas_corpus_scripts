"""Align Khakas and Russian FLORES+ by sentence ID and export CSV."""

import argparse
from pathlib import Path

from datasets import load_dataset


def align_flores_translations(khakas, russian):
    """Return Khakas and Russian FLORES+ texts aligned by sentence ID."""
    if khakas["id"].duplicated().any() or russian["id"].duplicated().any():
        raise ValueError("FLORES+ sentence IDs must be unique within a split")

    khakas_ids = set(khakas["id"])
    russian_ids = set(russian["id"])
    if khakas_ids != russian_ids:
        raise ValueError("Khakas and Russian FLORES+ sentence IDs do not match")

    return khakas[["id", "text"]].rename(columns={"text": "kjh"}).merge(
        russian[["id", "text"]].rename(columns={"text": "ru"}),
        on="id",
        how="left",
        validate="one_to_one",
        sort=False,
    )


def main():
    parser = argparse.ArgumentParser(description="Собрать параллельный CSV для FLORES+.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--split", choices=("dev", "devtest"), default="devtest")
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"Файл уже существует: {args.output}")
    dataset = "openlanguagedata/flores_plus"
    khakas = load_dataset(dataset, "kjh_Cyrl", split=args.split).to_pandas()
    russian = load_dataset(dataset, "rus_Cyrl", split=args.split).to_pandas()
    pairs = align_flores_translations(khakas, russian)
    pairs.to_csv(args.output, index=False, mode="x")


if __name__ == "__main__":
    main()
