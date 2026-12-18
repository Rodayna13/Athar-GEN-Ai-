"""Smart University Assistant - command line app.

Usage:
  python app.py            # interactive chat
  python app.py --report   # student marks analysis report
  python app.py --mock     # force offline mock mode (no API key needed)
"""
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent / "src"))

import config  # noqa: E402
from analysis import load_students, print_report  # noqa: E402
from assistant import Assistant  # noqa: E402


def main() -> None:
    if "--report" in sys.argv:
        print(print_report(load_students(config.DATA_FILE)))
        return
    bot = Assistant(use_mock=True if "--mock" in sys.argv else None)
    print(f"Smart University Assistant ({'MOCK mode' if bot.mock else config.MODEL}). "
          "Type 'usage' for token stats, 'exit' to quit.")
    while True:
        try:
            q = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            break
        if q.lower() == "usage":
            print(bot.tracker.report())
            continue
        print("Assistant:", bot.ask(q))
    print("\n" + bot.tracker.report())


if __name__ == "__main__":
    main()
