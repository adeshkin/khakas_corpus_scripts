"""Shared Unicode and punctuation normalization for corpus preprocessing."""

# Based on https://github.com/facebookresearch/stopes/blob/2be1bb8f67a38588eef3dfce204679d180a2c921/stopes/pipelines/monolingual/monolingual_line_processor.py
import re
import sys
import unicodedata

from sacremoses import MosesPunctNormalizer


def get_non_printing_char_replacer(replace_by=" "):
    replacements = {
        codepoint: replace_by
        for codepoint in range(sys.maxunicode + 1)
        if unicodedata.category(chr(codepoint)).startswith("C")
    }
    return lambda text: text.translate(replacements)


def make_normalizer(preserve=frozenset()):
    normalizer = MosesPunctNormalizer(lang="en")
    substitutions = []
    for pattern, replacement in normalizer.substitutions:
        pattern_text = pattern.pattern if isinstance(pattern, re.Pattern) else pattern
        if not any(symbol in pattern_text or symbol in replacement for symbol in preserve):
            substitutions.append((re.compile(pattern), replacement))
    normalizer.substitutions = substitutions
    return normalizer


replace_nonprint = get_non_printing_char_replacer()


def normalize_text(text, normalizer):
    clean = replace_nonprint(normalizer.normalize(text))
    return unicodedata.normalize("NFKC", clean).strip()
