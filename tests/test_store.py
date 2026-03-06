import tempfile

from promptvcs.bench import score
from promptvcs.diff import word_diff
from promptvcs.store import Store


def test_commit_and_resolve():
    with tempfile.TemporaryDirectory() as d:
        s = Store(root=d)
        s.commit("p", "you are a helpful bot", "v1")
        s.commit("p", "you are a terse bot", "v2")
        hist = s.history("p")
        assert len(hist) == 2
        assert s.read(s.resolve("p", "HEAD")) == "you are a terse bot"
        assert s.read(s.resolve("p", "HEAD~1")) == "you are a helpful bot"


def test_dedupes_identical_commits():
    with tempfile.TemporaryDirectory() as d:
        s = Store(root=d)
        s.commit("p", "same text", "a")
        assert s.commit("p", "same text", "b") is None
        assert len(s.history("p")) == 1


def test_word_diff_marks_changes():
    out = word_diff("the quick fox", "the slow fox")
    assert "slow" in out and "quick" in out


def test_score_rewards_keywords():
    assert score("a summary about cats and dogs", ["cats", "dogs"]) > 0.5
    assert score("unrelated", ["cats", "dogs"]) < 0.5
