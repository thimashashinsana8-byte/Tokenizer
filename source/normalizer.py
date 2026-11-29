import unicodedata


def normalize_text(text, lowercase=False):
    normalized = unicodedata.normalize("NFC", text)
    if lowercase:
        normalized = normalized.lower()
    return normalized
