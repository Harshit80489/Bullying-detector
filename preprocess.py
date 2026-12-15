"""Notebook (v5) ka preprocessing, jaisa ka taisa: tags hatao, emoji -> words, leet/spacing decode."""
import re, unicodedata
from functools import lru_cache

URL_RE     = re.compile(r"(?:https?://|www\.)\S+", re.I)
EMAIL_RE   = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
HTML_RE    = re.compile(r"<[^>/]+/?>|</[^>]+>")
RT_RE      = re.compile(r"^\s*RT\s+(?=@)", re.I)
MENTION_RE = re.compile(r"(?<![\w@])@[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*")
GLUED_RE   = re.compile(r"(?<=\w)@(?=[A-Za-z0-9_]*\d)[A-Za-z0-9_]{4,}")
HASHTAG_RE = re.compile(r"#(\w+)")

def strip_tags(text):
    t = str(text)
    t = HTML_RE.sub(" ", t); t = URL_RE.sub(" ", t); t = EMAIL_RE.sub(" ", t); t = RT_RE.sub("", t)
    t = GLUED_RE.sub(" ", t); t = MENTION_RE.sub(" ", t); t = HASHTAG_RE.sub(r" \1 ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r"^[\s:,\-]+", "", t)

def is_emoji_char(ch):
    o = ord(ch)
    return (0x1F300 <= o <= 0x1FAFF) or (0x2600 <= o <= 0x27BF) or (0x1F1E6 <= o <= 0x1F1FF) or o in (0x2B50, 0x2B55, 0x203C, 0x2049)

@lru_cache(maxsize=None)
def _emoji_name(ch):
    return (unicodedata.name(ch, "emoji").lower()).replace("_", " ")

def demojize(text, max_run=2):
    out, prev, run = [], None, 0
    for ch in text:
        if is_emoji_char(ch):
            run = run + 1 if ch == prev else 1
            prev = ch
            if run <= max_run: out.append(f" {_emoji_name(ch)} ")
        elif ch in ("‍", "️") or 0x1F3FB <= ord(ch) <= 0x1F3FF:
            continue
        else:
            out.append(ch); prev = None
    return re.sub(r"\s+", " ", "".join(out)).strip()

LEET_DEC = str.maketrans({"4": "a", "@": "a", "3": "e", "1": "i", "0": "o", "$": "s", "5": "s", "7": "t", "8": "b"})
UNIT_RE = re.compile(r"\d+(st|nd|rd|th|am|pm|k|kg|km|min|hrs)", re.I)

def decode_leet(text):
    out = []
    for tok in text.split():
        if len(re.findall(r"[A-Za-z]", tok)) >= 2 and re.search(r"[0-9$@]", tok) and not UNIT_RE.fullmatch(tok.strip(".,!?")):
            tok = tok.translate(LEET_DEC)
        out.append(tok)
    return " ".join(out)

def collapse_spaced(text):
    out, run = [], []
    def flush():
        if len(run) >= 3: out.append("".join(run))
        else: out.extend(run)
        run.clear()
    for t in text.split():
        if len(t) == 1 and t.isalpha(): run.append(t)
        else: flush(); out.append(t)
    flush()
    return " ".join(out)

def squeeze_repeats(text): return re.sub(r"(.)\1{2,}", r"\1\1", text)

def decode(text): return squeeze_repeats(decode_leet(collapse_spaced(text)))

def clean(text):
    """Model input: tags hatao + emoji -> words."""
    return demojize(strip_tags(text))

def clean_decoded(text):
    """Inference input: clean + obfuscation decode (notebook ka '+decode' setting)."""
    return decode(clean(text))
