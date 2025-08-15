\
import argparse
import os
from .engine import IAMEngine
from .chat import Copilot

def main():
    parser = argparse.ArgumentParser(description="IAM Copilot CLI")
    parser.add_argument("--data", default=os.path.join(os.path.dirname(__file__), "..", "data", "mock_iam_data.json"),
                        help="Path to mock data JSON")
    args = parser.parse_args()

    engine = IAMEngine.from_path(args.data)
    bot = Copilot(engine)

    print("👋 IAM Copilot ready. Type 'help' for commands. Type 'quit' to exit.\n")
    while True:
        try:
            text = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if text.strip().lower() in ("quit", "exit"):
            print("Goodbye.")
            break
        print(bot.handle(text))
        print()

if __name__ == "__main__":
    main()
