"""Export the Russian and Khakas columns of Sumi as parallel CSV."""

import argparse
from pathlib import Path

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description="Сохранить параллельные пары Sumi из Parquet.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", default="hf://datasets/averoo/sumi/data/prompts.parquet")
    args = parser.parse_args()
    pairs = pd.read_parquet(args.source, columns=["ru", "kjh"])
    pairs.to_csv(args.output, index=False, mode="x")


if __name__ == "__main__":
    main()
