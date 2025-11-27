import sys

from mirsymahx import cli


class _DummyCard:
    def __init__(self, claim: str, answer: str):
        self.claim = claim
        self.answer = answer

    def to_dict(self):
        return {"claim": self.claim, "draft_answer": self.answer}


def test_cli_supports_positional_arguments(monkeypatch, capsys):
    question = "What is negligence?"
    answer = "Negligence requires duty, breach, causation, and damages."

    def fake_analyze(**kwargs):
        return _DummyCard(kwargs["question"], kwargs["draft_answer"])

    monkeypatch.setattr(cli, "analyze_legal_answer", fake_analyze)
    monkeypatch.setattr(sys, "argv", ["mirsymahx.cli", question, answer])

    exit_code = cli.main()

    assert exit_code == 0
    output = capsys.readouterr().out
    assert question in output
    assert answer in output
