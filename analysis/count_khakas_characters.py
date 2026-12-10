"""Count Khakas alphabet characters in a plain UTF-8 text file."""

import argparse
from collections import Counter
from pathlib import Path

KHAKAS_ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюяёіғңҷӧӱ"


def count_characters(source: Path) -> Counter[str]:
    with source.open(encoding="utf-8-sig") as stream:
        counts = Counter(char for line in stream for char in line.lower())
    return Counter({char: counts[char] for char in KHAKAS_ALPHABET})


def main() -> None:
    parser = argparse.ArgumentParser(description="Посчитать буквы хакасского алфавита в UTF-8 тексте.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        for char, count in count_characters(args.input).most_common():
            print(f"{char}\t{count}")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
