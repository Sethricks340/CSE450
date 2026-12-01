import re
from pathlib import Path

# Update these paths to match your files in VS Code
input_path = Path("mormon.txt")
output_path = Path("cleaned_book_of_mormon.txt")


def clean_scripture_text(text: str) -> str:
    # 1. Remove full verse citation lines like "1 Nephi 1:1" or "Alma 32:21"
    text = re.sub(r"^\s*\d?\s*[A-Za-z]+\s+\d+:\d+\s*$", "", text, flags=re.MULTILINE)

    # 2. Remove standalone "Chapter <number>" lines
    text = re.sub(r"^\s*Chapter\s+\d+\s*$", "", text, flags=re.MULTILINE | re.IGNORECASE)

    # 3. Remove book/chapter header lines like "1 Nephi 1" (but keep "1 Nephi" when not followed by a chapter number)
    text = re.sub(r"^\s*\d?\s*[A-Za-z]+\s+\d+\s*$", "", text, flags=re.MULTILINE)

    # 4. Remove leading verse numbers at the start of lines (e.g., " 1 I, Nephi..." -> "I, Nephi...")
    text = re.sub(r"^\s*\d+\s+", "", text, flags=re.MULTILINE)

    # 5. Collapse 3 or more blank lines down to 2 blank lines for tidy spacing
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip() + "\n"


def main() -> None:
    if not input_path.exists():
        raise FileNotFoundError(
            f"Could not find '{input_path}'. Place your .txt file in the same folder or update input_path."
        )

    raw_text = input_path.read_text(encoding="utf-8")
    cleaned_text = clean_scripture_text(raw_text)
    output_path.write_text(cleaned_text, encoding="utf-8")
    print(f"Saved cleaned text to {output_path.resolve()}")


if __name__ == "__main__":
    main()