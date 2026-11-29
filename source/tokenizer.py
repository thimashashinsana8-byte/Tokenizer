import json
from collections import Counter

import regex
from normalizer import normalize_text

PAD, UNK, BOS, EOS = "<pad>", "<unk>", "<bos>", "<eos>"
SPECIAL_TOKENS = [PAD, UNK, BOS, EOS]

DATE_PATTERN = r"\d{4}-\d{2}-\d{2}"
NUMBER_PATTERN = r"\d+(?:\.\d+)?"

EMOJI_PATTERN = (
    r"\p{Extended_Pictographic}"
    r"(?:\uFE0F|\p{Emoji_Modifier})?"
    r"(?:\u200D\p{Extended_Pictographic}"
    r"(?:\uFE0F|\p{Emoji_Modifier})?)*"
)


CHARS = r"\p{L}\p{M}\p{N}_"
WORD_PATTERN = (
    rf"[{CHARS}][{CHARS}\u200D]*"
    rf"(?:['’][{CHARS}][{CHARS}\u200D]*)*"
)

OTHER_PATTERN = r"[^\s]"

TOKEN_PATTERN = (
        DATE_PATTERN
        + "|"
        + NUMBER_PATTERN
        + "|"
        + EMOJI_PATTERN
        + "|"
        + WORD_PATTERN
        + "|"
        + OTHER_PATTERN
)

COMPILED = regex.compile(TOKEN_PATTERN)


def tokenize(text, lowercase=False):
    text = normalize_text(text, lowercase)
    return COMPILED.findall(text)


class Tokenizer:
    def __init__(self, lowercase=False):
        self.lowercase = lowercase
        self.token_to_id = {}
        self.id_to_token = {}

    def __len__(self):
        return len(self.token_to_id)

    def train(self, path, vocab_size=5000, min_freq=1):
        """Build the vocabulary from a UTF-8 .txt file (one sentence per line)."""
        counter = Counter()

        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    counter.update(tokenize(line, self.lowercase))

        if not counter:
            raise ValueError("The corpus file is empty.")

        ranked = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
        ranked = [(t, c) for t, c in ranked if c >= min_freq]
        ranked = ranked[: max(vocab_size - len(SPECIAL_TOKENS), 0)]

        tokens = SPECIAL_TOKENS + [t for t, _ in ranked]
        self._set_vocab(tokens)
        self.total_words_seen = sum(counter.values())
        self.unique_words_seen = len(counter)

    def _set_vocab(self, tokens):
        self.token_to_id = {t: i for i, t in enumerate(tokens)}
        self.id_to_token = {i: t for t, i in self.token_to_id.items()}

    def tokenize(self, text):
        return tokenize(text, self.lowercase)

    def encode(self, text, add_special_tokens=False):
        unk = self.token_to_id[UNK]
        ids = [self.token_to_id.get(t, unk) for t in self.tokenize(text)]
        if add_special_tokens:
            ids = [self.token_to_id[BOS]] + ids + [self.token_to_id[EOS]]
        return ids

    def decode(self, ids, skip_special_tokens=False):
        tokens = []
        for i in ids:
            tok = self.id_to_token.get(i, UNK)
            if skip_special_tokens and tok in (PAD, BOS, EOS):
                continue
            tokens.append(tok)
        text = " ".join(tokens)
        text = regex.sub(r"\s+([.,!?;:%)\]}])", r"\1", text)
        text = regex.sub(r"([(\[{])\s+", r"\1", text)
        return text

    def save(self, path):
        tokens = [self.id_to_token[i] for i in range(len(self))]
        data = {"lowercase": self.lowercase, "tokens": tokens}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        tok = cls(lowercase=data["lowercase"])
        tok._set_vocab(data["tokens"])
        return tok
