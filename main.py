import argparse
import os
from pathlib import Path

from openai import OpenAI


DEFAULT_NOTES = """Customer interview findings:
- Users want faster onboarding
- Pricing page is confusing for first-time visitors
- Teams want an export feature
- Main risk: setup still feels too technical
"""


def load_env_file() -> None:
    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def read_notes(path_arg: str | None) -> str:
    if not path_arg:
        return DEFAULT_NOTES

    file_path = Path(path_arg)
    if not file_path.exists():
        raise FileNotFoundError(f"Could not find notes file: {file_path}")
    return file_path.read_text(encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("notes_file", nargs="?")
    args = parser.parse_args()

    load_env_file()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError('Missing OPENAI_API_KEY in ".env".')

    notes = read_notes(args.notes_file)
    client = OpenAI(api_key=api_key)

    prompt = (
        "Turn the following notes into a markdown report with these sections: "
        "Summary, Key Insights, Action Items, Risks.\n\n"
        f"Notes:\n{notes}"
    )

    response = client.responses.create(
        model="gpt-5",
        input=prompt,
    )

    output_path = Path(__file__).with_name("report.md")
    output_path.write_text(response.output_text, encoding="utf-8")
    print(f"Saved report to: {output_path}")


if __name__ == "__main__":
    main()
