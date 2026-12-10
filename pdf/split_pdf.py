"""Split a PDF into non-overlapping chunks without changing the source."""

import argparse
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError


def split_pdf(
    source: Path,
    output_dir: Path,
    *,
    pages_per_part: int | None = None,
    after_pages: list[int] | None = None,
) -> list[Path]:
    if (pages_per_part is None) == (after_pages is None):
        raise ValueError("Укажите либо размер части, либо номера страниц для разреза.")
    reader = PdfReader(source)
    total = len(reader.pages)
    if total < 1:
        raise ValueError("В PDF нет страниц.")
    if pages_per_part is not None:
        if pages_per_part < 1:
            raise ValueError("Размер части должен быть больше нуля.")
        boundaries = list(range(pages_per_part, total, pages_per_part))
    else:
        boundaries = list(after_pages or [])
        if boundaries != sorted(set(boundaries)) or any(not 1 <= page < total for page in boundaries):
            raise ValueError(f"Номера страниц должны возрастать и быть в диапазоне 1–{total - 1}.")

    output_dir.mkdir()
    outputs = []
    borders = [0, *boundaries, total]
    for index, (start, end) in enumerate(zip(borders, borders[1:]), start=1):
        output = output_dir / f"part_{index:03}_{start + 1}-{end}.pdf"
        writer = PdfWriter()
        for number in range(start, end):
            writer.add_page(reader.pages[number])
        with output.open("xb") as stream:
            writer.write(stream)
        outputs.append(output)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Разделить PDF на части в новом каталоге.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output_dir", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pages-per-part", type=int)
    mode.add_argument("--after-pages", type=int, nargs="+", help="Последние страницы частей, счёт с 1")
    args = parser.parse_args()
    try:
        paths = split_pdf(args.input, args.output_dir, pages_per_part=args.pages_per_part, after_pages=args.after_pages)
    except (OSError, ValueError, PdfReadError) as error:
        parser.error(str(error))
    print(*paths, sep="\n")


if __name__ == "__main__":
    main()
