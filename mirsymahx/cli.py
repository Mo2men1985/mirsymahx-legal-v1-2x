import argparse
import json
import sys

from .service import analyze_legal_answer


def main() -> int:
    parser = argparse.ArgumentParser(description="MirsymaHX legal ProofCard generator")
    parser.add_argument("question_arg", nargs="?", help="Legal question or claim text (positional)")
    parser.add_argument("answer_arg", nargs="?", help="Draft legal answer to validate (positional)")
    parser.add_argument("--question", dest="question_flag", help="Legal question or claim text")
    parser.add_argument("--answer", dest="answer_flag", help="Draft legal answer to validate")
    parser.add_argument("--jurisdiction", help="Jurisdiction hint", default=None)
    parser.add_argument("--area", help="Area of law hint", default=None)
    args = parser.parse_args()

    question = args.question_flag or args.question_arg
    answer = args.answer_flag or args.answer_arg

    if not question:
        parser.error("A question/claim is required (provide --question or positional question)")

    # Allow piping the drafted answer via stdin when flags/positionals are not provided.
    if not answer:
        stdin_value = sys.stdin.read().strip()
        if not stdin_value:
            parser.error("A draft answer is required (provide --answer, positional answer, or stdin)")
        answer = stdin_value

    card = analyze_legal_answer(
        question=question,
        draft_answer=answer,
        jurisdiction_hint=args.jurisdiction,
        area_of_law_hint=args.area,
    )
    json.dump(card.to_dict(), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
