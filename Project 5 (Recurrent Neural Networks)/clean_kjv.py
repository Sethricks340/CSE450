from pathlib import Path
import re


def clean_verses(
    input_path: Path,
    output_path: Path,
    *,
    keep_reference: bool = False,
    remove_brackets: bool = True,
) -> int:
    """Clean verse lines from a KJV text file and write them to output_path."""
    cleaned_lines: list[str] = []

    # Matches verse lines starting with "<Book> <Chapter>:<Verse>\t<Text>"
    verse_pattern = re.compile(r"^.+?\s+\d+:\d+\t(.*)$")

    with input_path.open("r", encoding="utf-8") as infile:
        for raw_line in infile:
            line = raw_line.strip()
            if not line:
                continue

            match = verse_pattern.match(line)
            if not match:
                # Skips header/attribution lines such as "KJV" or BibleProtector credits
                continue

            verse_text = match.group(1).strip()

            if remove_brackets:
                # Remove bracketed insertions like [was] and collapse any resulting double spaces
                verse_text = re.sub(r"\s*\[[^\]]*\]\s*", " ", verse_text)
                verse_text = re.sub(r"\s{2,}", " ", verse_text).strip()

            if keep_reference:
                ref = line.split("\t", 1)[0]
                cleaned_lines.append(f"{ref}: {verse_text}")
            else:
                cleaned_lines.append(verse_text)

    output_path.write_text("\n".join(cleaned_lines) + "\n", encoding="utf-8")
    return len(cleaned_lines)


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    src_file = base_dir / "kjv.txt"
    out_file = base_dir / "kjv_cleaned.txt"

    count = clean_verses(
        input_path=src_file,
        output_path=out_file,
        keep_reference=False,   # Set to True if you want "Genesis 1:1: ..."
        remove_brackets=True,   # Set to False to keep [was], [of], etc.
    )
    print(f"Wrote {count} cleaned verses to {out_file}")