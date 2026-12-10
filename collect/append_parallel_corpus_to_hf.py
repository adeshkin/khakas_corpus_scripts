"""Validate and append new translations to an existing Hugging Face corpus."""

import argparse
from pathlib import Path

from datasets import Dataset, concatenate_datasets, load_dataset
import pandas as pd


SOURCE_METADATA = {'khakaschiry': ['газета "Хакас чирі"',
                     '"Khakas Chiry" newspaper',
                     'газетная статья',
                     'newspaper article',
                     'https://www.khakaschiry.ru/',
                     'khakas-chiry-newspaper'],
     'khakaschiry_akciya_lydi': ['газета "Хакас чирі"',
                     '"Khakas Chiry" newspaper',
                     'газетная статья',
                     'newspaper article',
                     'https://www.khakaschiry.ru/',
                     'khakas-chiry-newspaper'],
    'khakaschiry_akciya_nn': ['газета "Хакас чирі"',
                         '"Khakas Chiry" newspaper',
                         'газетная статья',
                         'newspaper article',
                         'https://www.khakaschiry.ru/',
                         'khakas-chiry-newspaper'],
     'uchebniki_fixed': ['Школьные учебники, научные статьи, литература',
                         'School textbooks, scientific articles, literature',
                         'образование',
                         'education',
                         'none',
                         'khakas-materials'],
      'uchebniki': ['Школьные учебники, научные статьи, литература',
                               'School textbooks, scientific articles, literature',
                               'образование',
                               'education',
                               'none',
                               'khakas-materials'],
        'shulbaeva choohtar': ['Шулбаева Чоохтар',
                                       "Shulbayeva's stories",
                                       'сборник рассказов и очерков',
                                       'collection of short stories and essays',
                                       'none',
                                       'khakas-materials'],
         'my examples': ['Повседневные фразы',
                                               "Everyday phrases",
                                               'многодоменный',
                                               'multi-domain',
                                               'none',
                                               'russian-materials'],
        'spontaneous common voice interface': ['Интерфейс spontaneous common voice',
                        "Spontaneous common voice interface",
                        'технический',
                        'technical',
                        'none',
                        'russian-materials'],
        'common voice interface': ['Интерфейс common voice',
                                "Common voice interface",
                                'технический',
                                'technical',
                                'none',
                                'russian-materials'],
        'Trunova': ['Рассказы для детей',
                    "Stories for children",
                    'сборник рассказов и очерков',
                                                           'collection of short stories and essays',
                                                           'none',
                    'russian-materials'],
        'averoo_sumi_ru_alpaca': ['Промпт для нейросетей',
            "Prompt for neural networks",
            'многодоменный',
                                                            'multi-domain',
                                                            'none',
                                                            'russian-materials'],
        'ru_alpaca': ['Промпт для нейросетей',
            "Prompt for neural networks",
            'многодоменный',
            'multi-domain',
            'none',
            'russian-materials'],
        'gwmt': ['google/wmt24pp',
                    "google/wmt24pp",
                    'многодоменный',
                    'multi-domain',
                    'https://huggingface.co/datasets/google/wmt24pp',
                    'russian-materials'],
        'coregrammar': ['Сложное предложение',
                "Complex sentence",
                'многодоменный',
                'multi-domain',
                'none',
                'russian-materials'],

    }


def build_updated_dataset(current_dataset, df1):
    df1 = df1.copy()
    missing_sources = df1.loc[~df1['Полное название'].isin(SOURCE_METADATA), 'Полное название'].unique()
    if len(missing_sources):
        raise ValueError(f"Неизвестные источники: {missing_sources.tolist()}")

    metadata_columns = [
        'source_name_ru', 'source_name_en', 'domain_ru', 'domain_en',
        'source_url', 'source_id',
    ]
    for i, column in enumerate(metadata_columns):
        df1[column] = df1['Полное название'].map(lambda source: SOURCE_METADATA[source][i])

    df1 = df1.rename(columns={
        'Русский': 'ru',
        'Хакасский': 'kjh',
        'Исходный язык': 'source_language',
    })
    df1['source_language'] = df1['source_language'].map({
        'Русский': 'ru',
        'Хакасский': 'kjh',
    })
    df = df1[current_dataset.column_names]


    for column in df.columns:
        invalid = df[column].isna() | df[column].str.strip().eq('')
        if invalid.any():
            raise ValueError(f"Пустые значения в {column}: {int(invalid.sum())} строк")

    new_rows_dataset = Dataset.from_pandas(
        df,
        features=current_dataset.features,
        preserve_index=False,
    )
    return concatenate_datasets([current_dataset, new_rows_dataset])


def main():
    parser = argparse.ArgumentParser(description="Добавить строки в параллельный корпус на Hugging Face.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--repo", default="adeshkin/khakas-russian-parallel-corpus")
    parser.add_argument("--push", action="store_true", help="Опубликовать результат; без флага только проверка")
    args = parser.parse_args()
    current_dataset = load_dataset(args.repo, split="train")
    updated = build_updated_dataset(current_dataset, pd.read_csv(args.input))
    print(f"Строк до: {len(current_dataset)}; после: {len(updated)}")
    if args.push:
        updated.push_to_hub(
            args.repo, split="train",
            commit_message="Update Khakas-Russian parallel corpus with new translations",
        )
    else:
        print("Проверка завершена. Ничего не опубликовано.")


if __name__ == "__main__":
    main()
