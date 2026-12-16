"""Generate a private signing secret once. Never print its value."""

from pathlib import Path
from dotenv import dotenv_values
import secrets
import os
import re


def main():
    path = Path(__file__).resolve().parents[1] / ".env"
    if not path.exists():
        path.write_bytes(path.with_name(".env.example").read_bytes())
    if os.getenv("AUTH_SECRET") or dotenv_values(path).get("AUTH_SECRET"):
        return
    text = path.read_text(encoding="utf-8")
    line = "AUTH_SECRET=" + secrets.token_urlsafe(64)
    if re.search(r"(?m)^AUTH_SECRET=[ \t]*$", text):
        text = re.sub(r"(?m)^AUTH_SECRET=[ \t]*$", line, text)
    else:
        text += "\n" + line + "\n"
    path.write_text(text, encoding="utf-8")
    print("Local authentication signing key prepared.")


if __name__ == "__main__":
    main()
