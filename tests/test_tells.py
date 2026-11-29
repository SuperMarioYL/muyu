"""Tell library: every pattern compiles and fires on its own example."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from muyu.scorer import score_text
from muyu.tells import load_tells


def test_every_pattern_compiles():
    for t in load_tells():
        re.compile(t.pattern)  # already compiled in Tell; this re-asserts validity


def test_every_tell_fires_on_its_own_example_before():
    """A tell that cannot match its own example is dead weight in the library.

    v0.2.0 shipped ten such rules (tense/article/possessive/adjacency gaps) and
    the old "85% of tells must fire" tolerance hid them, so the advertised rule
    count did not match the scorer's recall.
    """
    missing = [t.id for t in load_tells() if not t.regex.search(t.example_before)]
    assert not missing, f"{len(missing)} tells never match their own example_before: {missing}"


def test_example_after_strings_are_mostly_clean():
    lib = load_tells()
    clean = [t.id for t in lib if not t.regex.search(t.example_after)]
    # a few afters keep the corrected phrase, which other tells legitimately match
    assert len(clean) >= 0.90 * len(lib), f"only {len(clean)}/{len(lib)} afters are clean"


def test_suitable_for_is_not_a_tell():
    """`suitable for` is correct English; the tell is `suit sb` without `for`."""
    report = score_text("This course is suitable for beginners.")
    assert report.hits == [], [h.tell_id for h in report.hits]
    assert report.score >= 95


def test_suit_for_still_fires():
    report = score_text("This camera suits for beginners.")
    assert [h.tell_id for h in report.hits] == ["suit-for"]


def test_platform_packs_load():
    from muyu.tells import load_platform

    for name in ("instagram", "tiktok", "substack"):
        p = load_platform(name)
        for key in ("hook_norm", "paragraph_rhythm", "caption_norm", "avoid", "length"):
            assert key in p and p[key], f"{name}.{key} missing"
        assert p["platform"] == name
