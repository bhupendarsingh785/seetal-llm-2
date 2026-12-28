"""hindi_lang.py + emotion lexicon ke test."""
import re
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import hindi_lang as hl

DEV = re.compile(r"[\u0900-\u097F]")


def test_lexicon_8_emotions():
    lex = hl.load_lexicon()
    assert set(lex) == {"prem", "haasya", "shok", "krodh", "utsaah", "bhay", "jugupsa", "vismay", "chinta", "lajja"}


def test_each_has_words_and_phrases():
    lex = hl.load_lexicon()
    for e, d in lex.items():
        assert len(d["words"]) >= 8, e
        assert len(d["phrases"]) >= 3, e
        assert d["hindi"] and DEV.search(d["hindi"]), e


def test_words_devanagari_no_dupes():
    lex = hl.load_lexicon()
    for e, d in lex.items():
        assert len(set(d["words"])) == len(d["words"]), e
        for w in d["words"]:
            assert DEV.search(w), (e, w)


def test_helpers():
    lex = hl.load_lexicon()
    assert hl.words_for("shok", lex)
    assert hl.phrases_for("vismay", lex)
    assert hl.words_for("nope", lex) == []


def test_sentence_basic():
    for e in hl.load_lexicon():
        s = hl.sentence(e, seed=1)
        assert s and DEV.search(s), e
        assert s[-1] in "।!", e
        lex = hl.load_lexicon()
        assert any(w in s for w in lex[e]["words"]) or any(p in s for p in lex[e]["phrases"]), e


def test_sentence_deterministic_and_topic():
    a = hl.sentence("shok", "बारिश", seed=3)
    b = hl.sentence("shok", "बारिश", seed=3)
    assert a == b
    assert any("बारिश" in hl.sentence("shok", "बारिश", seed=i) for i in range(20))
    assert hl.sentence("nope") is None


def test_sentences_unique():
    out = hl.sentences("prem", 4, seed=1)
    assert len(out) == 4 and len(set(out)) == 4
