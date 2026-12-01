from pathlib import Path
from datasets import load_dataset


def build_split_wiki_txt(
    prefix: str = "wikipedia_part",
    chunk_mb: float = 50.0,
    total_mb: float = 250.0,
) -> None:
    chunk_bytes = int(chunk_mb * 1024 * 1024)
    total_bytes = int(total_mb * 1024 * 1024)

    ds = load_dataset("wikimedia/wikipedia", "20231101.en", split="train", streaming=True)

    total_written = 0
    part_written = 0
    part_num = 1
    articles_saved = 0

    def open_part(idx: int):
        path = Path(f"{prefix}_{idx:02d}.txt")
        return path, path.open("w", encoding="utf-8")

    out_path, f = open_part(part_num)

    try:
        for row in ds:
            title = (row.get("title") or "").strip()
            text = (row.get("text") or "").strip()
            if not text:
                continue

            chunk = f"{title}\n\n{text}\n\n---\n\n"
            encoded = chunk.encode("utf-8")

            # Stop if we hit the overall target size
            if total_written + len(encoded) > total_bytes:
                break

            # Start a new part file if this chunk would exceed chunk_mb
            if part_written > 0 and (part_written + len(encoded) > chunk_bytes):
                f.close()
                print(f"Finished {out_path} ({part_written / (1024 * 1024):.2f} MB)")
                part_num += 1
                part_written = 0
                out_path, f = open_part(part_num)

            f.write(chunk)
            part_written += len(encoded)
            total_written += len(encoded)
            articles_saved += 1

            if articles_saved % 2000 == 0:
                print(
                    f"Saved {articles_saved} articles "
                    f"({total_written / (1024 * 1024):.1f} MB total)..."
                )
    finally:
        f.close()
        if part_written > 0:
            print(f"Finished {out_path} ({part_written / (1024 * 1024):.2f} MB)")

    print(
        f"Done: {articles_saved} articles across {part_num} file(s) "
        f"({total_written / (1024 * 1024):.2f} MB total)"
    )


if __name__ == "__main__":
    build_split_wiki_txt(prefix="wikipedia_part", chunk_mb=50.0, total_mb=250.0)