"""Append gallery previews that Pages CMS has not added to the order files."""

import json
from pathlib import Path


def sync_order(collection, order_file):
    order = json.loads(order_file.read_text(encoding="utf-8"))
    images = order["images"]
    entries = []
    for path in sorted(collection.glob("*.json")):
        entry = json.loads(path.read_text(encoding="utf-8"))
        if collection.name == "tattoos" and entry.get("video"):
            preview = entry.get("thumbnail") or entry.get("image")
        else:
            preview = entry.get("image") or entry.get("thumbnail")

        if isinstance(preview, str) and preview.startswith(("/assets/", "assets/")):
            position = entry.get("display_order")
            if type(position) not in (int, float):
                position = float("inf")
            entries.append((position, "/" + preview.lstrip("/")))

    seen = {"/" + image.lstrip("/") for image in images}
    original_count = len(images)
    for _, preview in sorted(entries, key=lambda entry: entry[0]):
        if preview not in seen:
            images.append(preview)
            seen.add(preview)

    if len(images) != original_count:
        order_file.write_text(
            json.dumps(order, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    content = Path(__file__).resolve().parents[2] / "content"
    sync_order(content / "tattoos", content / "tattoo-order.json")
    sync_order(content / "studio", content / "studio-order.json")
