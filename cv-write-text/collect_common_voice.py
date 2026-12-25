import argparse
import csv
import re
import unicodedata
from itertools import chain
from pathlib import Path

from dotenv import load_dotenv
from razdel import sentenize, tokenize

from voice_quality import screen

BASE = "kjh-asr-sents"
SOURCES = ("khakas-russian-parallel-corpus", "khakas-monolingual-corpus",
           "kjh-mono-sents", "russian-khakas-base-phrases")
ALLOWED = re.compile(r'[А-ЯЁІҒҢҶӦӰа-яёіғңҷӧӱ .,!?":-]+')
ACRONYM = re.compile(r"[А-ЯЁІҒҢҶӦӰ]{2,}")
# After ALLOWED, word characters can only be letters.
LETTER_PAIR = re.compile(r"\w\w")


def key(text):
    return "".join(c for c in unicodedata.normalize("NFC", text).lower() if c.isalpha())


def candidates(text):
    text = unicodedata.normalize("NFC", text)
    # Replace pictograms with spaces so adjacent words stay separate.
    text = "".join(
        " " if unicodedata.category(c) in {"So", "Sk"} or c in "\u200d\ufe0e\ufe0f" else c
        for c in text
    )
    text = " ".join(text.split())
    for part in sentenize(text):
        s = re.sub(r"^[-–—]\s*", "", part.text).strip()
        s = re.sub(r" +([.,!?])", r"\1", s)
        if len(s) < 5 or "..." in s or s.count(",") > 3:
            continue
        if not ALLOWED.fullmatch(s) or ACRONYM.search(s):
            continue
        if not LETTER_PAIR.search(s):
            continue
        words = sum(any(c.isalpha() for c in t.text) for t in tokenize(s))
        if 3 <= words <= 15 and len(list(sentenize(s))) == 1:
            yield s


def corpus(name):
    from datasets import load_dataset

    for split in load_dataset("adeshkin/" + name).values():
        for row in split.select_columns(["kjh"]):
            if row["kjh"]:
                yield row["kjh"]


def local_csv(path, delimiter):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f, delimiter=delimiter)
        if "kjh" not in (rows.fieldnames or []):
            raise ValueError(f"{path}: нет столбца kjh, проверьте --delimiter")
        for row in rows:
            if row["kjh"]:
                yield row["kjh"]


def collect(base, sources):
    seen = {key(s) for s in base}
    seen.discard("")
    if not seen:
        raise ValueError("Пустой список исключений")
    print(BASE, len(seen), flush=True)
    result = []
    for name, rows in sources:
        before = len(result)
        for row in rows:
            for sentence in candidates(row):
                k = key(sentence)
                if k not in seen:
                    seen.add(k)
                    result.append(sentence)
        print(name, len(result) - before, flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, action="append", default=[])
    parser.add_argument("--exclude", type=Path, action="append", default=[])
    parser.add_argument("--delimiter", default=",")
    parser.add_argument("--out", type=Path, default=Path("common_voice"))
    parent = Path(__file__).resolve().parent.parent.parent
    parser.add_argument("--spell", type=Path, default=parent / "khakas-spellcheck")
    parser.add_argument("--morph", type=Path, default=parent / "khakas-morph-analyzer")
    args = parser.parse_args()
    load_dotenv()
    if args.out.exists():
        parser.error("Укажите новый каталог --out")
    sources = [(name, corpus(name)) for name in SOURCES]
    sources.extend((path, local_csv(path, args.delimiter)) for path in args.csv)
    previous = (local_csv(path, ",") for path in args.exclude)
    sentences = collect(chain(corpus(BASE), *previous), sources)
    accepted, review = screen(sentences, args.spell, args.morph)
    save(accepted, args.out, review)


def save(sentences, out, review=()):
    out.mkdir(parents=True)
    with (out / "review.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["kjh", "reason", "match"])
        writer.writerows(review)
    with (out / "sentences.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["kjh"])
        writer.writerows((s,) for s in sentences)
    for i in range(0, len(sentences), 1000):
        path = out / f"batch_{i // 1000 + 1:04d}.txt"
        path.write_text("\n".join(sentences[i:i+1000]) + "\n", encoding="utf-8")
    print("Всего", len(sentences))


if __name__ == "__main__":
    main()
