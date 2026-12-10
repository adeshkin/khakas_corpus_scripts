"""Normalize intermediate NLLB data; see normalize_csv.py for a portable CLI."""

import pandas as pd

if __package__:
    from .normalization import make_normalizer, normalize_text
else:
    from normalization import make_normalizer, normalize_text


mpn = make_normalizer()


def preproc_data(text):
    return normalize_text(text, mpn)


def main():
    path = '../data/khakas_russian_parallel_corpus_v1_fix_symbols_drop.csv'
    save_path = '../data/kv1_done.csv'
    df = pd.read_csv(path)
    df['Русский'] = df['Русский'].apply(lambda x: preproc_data(x))
    df['Хакасский'] = df['Хакасский'].apply(lambda x: preproc_data(x))
    df['Источник'] = df['Источник'].apply(lambda x: preproc_data(x))
    df.to_csv(save_path, index=False)

    path = '../data/til_para_corpus_fix_symbols_drop.csv'
    save_path = '../data/til_done.csv'
    df = pd.read_csv(path)
    df['Русский'] = df['Русский'].apply(lambda x: preproc_data(x))
    df['Хакасский'] = df['Хакасский'].apply(lambda x: preproc_data(x))
    df.to_csv(save_path, index=False)

    path = '../data/e_corpus_fix_symbols_drop.csv'
    save_path = '../data/ec_done.csv'
    df = pd.read_csv(path)
    df['Русский'] = df['Русский'].apply(lambda x: preproc_data(x))
    df['Хакасский'] = df['Хакасский'].apply(lambda x: preproc_data(x))
    df['Источник'] = df['Источник'].apply(lambda x: preproc_data(x))
    df.to_csv(save_path, index=False)

    path = '../data/vkloc_fix_symbols_drop.csv'
    save_path = '../data/vl_done.csv'
    df = pd.read_csv(path)
    df['Русский'] = df['Русский'].apply(lambda x: preproc_data(x))
    df['Хакасский'] = df['Хакасский'].apply(lambda x: preproc_data(x))
    df.to_csv(save_path, index=False)

    path = '../data/klr_fix_symbols_drop.csv'
    save_path = '../data/klr_done.csv'
    df = pd.read_csv(path)
    df['Русский'] = df['Русский'].apply(lambda x: preproc_data(x))
    df['Хакасский'] = df['Хакасский'].apply(lambda x: preproc_data(x))
    df['Источник'] = df['Источник'].apply(lambda x: preproc_data(x))
    df.to_csv(save_path, index=False)


def main_mono():
    path = '../data/mono_fix_symbols_drop.csv'
    save_path = '../data/mono_done.csv'
    df = pd.read_csv(path)
    df['Хакасский'] = df['Хакасский'].apply(lambda x: preproc_data(x))
    df['Источник'] = df['Источник'].apply(lambda x: preproc_data(x))
    df.to_csv(save_path, index=False)


if __name__ == "__main__":
    main_mono()
