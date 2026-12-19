"""Rebuild library/index.json and cover thumbnails from library/*.syscards.json."""
import base64, glob, hashlib, io, json, os, sys
from PIL import Image

LIB = "library"
THUMBS = os.path.join(LIB, "thumbs")
SUFFIX = ".syscards.json"
THUMB_W = 360

os.makedirs(THUMBS, exist_ok=True)
for old in glob.glob(os.path.join(THUMBS, "*")):
    os.remove(old)

decks = []
for path in sorted(glob.glob(os.path.join(LIB, "*" + SUFFIX))):
    fname = os.path.basename(path)
    slug = fname[: -len(SUFFIX)]
    raw = open(path, "rb").read()
    try:
        data = json.loads(raw.decode("utf-8"))
        if data.get("format") != "syscards-deck":
            raise ValueError("not a syscards-deck file")
        cards = [c for c in data["cards"] if isinstance(c, dict) and isinstance(c.get("image"), str)]
        if not cards:
            raise ValueError("no cards")
        if len(cards) > 10:
            raise ValueError("more than 10 cards")
    except Exception as e:
        print(f"SKIPPED {fname}: {e}", file=sys.stderr)
        continue

    cover_i = data.get("deck", {}).get("cover", 0)
    if not isinstance(cover_i, int) or not 0 <= cover_i < len(cards):
        cover_i = 0
    cover = cards[cover_i]

    entry = {
        "file": fname,
        "name": str(data.get("deck", {}).get("name") or slug),
        "count": len(cards),
        "v": hashlib.md5(raw).hexdigest()[:8],
        "coverFields": cover.get("fields", {}),
    }
    try:
        img_bytes = base64.b64decode(cover["image"].split(",", 1)[1])
        im = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
        bg = Image.new("RGBA", im.size, (14, 28, 42, 255))
        im = Image.alpha_composite(bg, im).convert("RGB")
        if im.width > THUMB_W:
            im = im.resize((THUMB_W, round(im.height * THUMB_W / im.width)), Image.LANCZOS)
        im.save(os.path.join(THUMBS, slug + ".jpg"), "JPEG", quality=82)
        entry["thumb"] = "thumbs/" + slug + ".jpg"
    except Exception as e:
        print(f"No thumbnail for {fname}: {e}", file=sys.stderr)
    decks.append(entry)

decks.sort(key=lambda d: d["name"].lower())
with open(os.path.join(LIB, "index.json"), "w", encoding="utf-8") as f:
    json.dump({"version": 1, "decks": decks}, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"Indexed {len(decks)} deck(s)")
