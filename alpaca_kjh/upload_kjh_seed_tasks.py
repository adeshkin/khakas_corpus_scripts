"""Загрузить русско-хакасские задания Alpaca в приватный датасет Hugging Face."""

import argparse
from pathlib import Path

from datasets import load_dataset
from huggingface_hub import DatasetCard, HfApi, get_token


REPO_ID = "adeshkin/kjh_ru_alpaca_seed_tasks"
DATA_FILE = Path(__file__).resolve().parent / "data" / "ru_alpaca_seed_tasks_kjh.jsonl"

CARD_TEXT = """# Задания Alpaca на английском, русском и хакасском языках

Датасет содержит задания Alpaca в русской и хакасской версиях. Для части
заданий также приведены английские оригиналы. Черновой перевод с русского
на хакасский выполнен Яндекс Переводчиком. В 2026 году перевод правил
Р. Г. Киргинеков.

## Что ещё нужно сделать

- Сверить хакасские задания с русскими версиями. При переводе задания
  могли стать некорректными. Проверить, что инструкция выполнима, а входные
  данные и ожидаемый ответ соответствуют ей.
- Проверить хакасские тексты на случайные латинские буквы, в том числе
  похожие на кириллицу, и на неверные варианты хакасских букв.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run", action="store_true", help="Только загрузить JSONL локально"
    )
    args = parser.parse_args()

    dataset = load_dataset("json", data_files=str(DATA_FILE), split="train")
    print(f"Загружено заданий из JSONL: {len(dataset)}")
    if args.dry_run:
        return

    token = get_token()
    if not token:
        raise SystemExit("Укажите HF_TOKEN с правом записи или выполните hf auth login.")

    api = HfApi(token=token)
    api.create_repo(REPO_ID, repo_type="dataset", private=True, exist_ok=True)
    if not api.dataset_info(REPO_ID).private:
        raise SystemExit(f"Сделайте датасет {REPO_ID} приватным перед загрузкой.")

    dataset.push_to_hub(REPO_ID, split="train", private=True, token=token)

    # Сохраняем сгенерированные push_to_hub метаданные таблицы и сплита.
    card = DatasetCard.load(REPO_ID, token=token)
    card.data.language = ["en", "ru", "kjh"]
    card.text = "\n" + CARD_TEXT
    card.push_to_hub(REPO_ID, token=token, commit_message="Обновить карточку датасета")
    print(f"https://huggingface.co/datasets/{REPO_ID}")


if __name__ == "__main__":
    main()
