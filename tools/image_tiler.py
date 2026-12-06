"""
image_tiler.py - split a large reference image into overlapping tiles for AI review.

Usage:
    pip install pillow
    python image_tiler.py big_image.jpg --rows 4 --cols 5 --overlap 0.1

Output (folder <image>_tiles/):
    00_overview.jpg      whole image, downscaled, with numbered grid drawn on it
    r1_c1.jpg ...        tiles, each < ~1 MB, named by grid position
    tiles_index.json     pixel bounds of every tile in the original image
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None  # allow very large Google Earth exports


def save_under(img, path, max_bytes=1_000_000, max_side=2000):
    img = img.convert("RGB")
    if max(img.size) > max_side:
        img.thumbnail((max_side, max_side), Image.LANCZOS)
    for q in (90, 85, 80, 70, 60, 50):
        img.save(path, "JPEG", quality=q, optimize=True)
        if os.path.getsize(path) <= max_bytes:
            return q
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image", nargs="?", help="image path (asked for if omitted)")
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--overlap", type=float, default=0.10, help="fraction of tile size")
    a = ap.parse_args()

    # Interactive mode: ask for anything not given on the command line
    while not a.image or not os.path.isfile(a.image):
        if a.image:
            print(f"File not found: {a.image}")
        a.image = input("Image path (drag the file here): ").strip().strip('"').strip("'").lstrip("& ").strip('"').strip("'")
    for key in ("rows", "cols"):
        val = input(f"{key} [{getattr(a, key)}]: ").strip()
        if val.isdigit() and int(val) > 0:
            setattr(a, key, int(val))

    img = Image.open(a.image)
    W, H = img.size
    tw, th = W / a.cols, H / a.rows
    ox, oy = int(tw * a.overlap), int(th * a.overlap)
    out = os.path.splitext(a.image)[0] + "_tiles"
    os.makedirs(out, exist_ok=True)

    index = {"source": os.path.basename(a.image), "size": [W, H],
             "rows": a.rows, "cols": a.cols, "tiles": []}

    overview = img.convert("RGB").copy()
    draw = ImageDraw.Draw(overview)
    lw = max(2, W // 800)
    try:
        font = ImageFont.truetype("arial.ttf", max(20, int(th / 6)))
    except OSError:
        font = ImageFont.load_default()

    for r in range(a.rows):
        for c in range(a.cols):
            x0, y0 = max(0, int(c * tw) - ox), max(0, int(r * th) - oy)
            x1, y1 = min(W, int((c + 1) * tw) + ox), min(H, int((r + 1) * th) + oy)
            name = f"r{r+1}_c{c+1}.jpg"
            save_under(img.crop((x0, y0, x1, y1)), os.path.join(out, name))
            index["tiles"].append({"file": name, "row": r + 1, "col": c + 1,
                                   "bbox_px": [x0, y0, x1, y1]})
            gx, gy = int(c * tw), int(r * th)
            draw.rectangle([gx, gy, int(gx + tw), int(gy + th)], outline="red", width=lw)
            draw.text((gx + lw * 4, gy + lw * 4), f"r{r+1}_c{c+1}", fill="yellow", font=font)

    save_under(overview, os.path.join(out, "00_overview.jpg"))
    with open(os.path.join(out, "tiles_index.json"), "w") as f:
        json.dump(index, f, indent=2)
    print(f"{a.rows * a.cols} tiles + overview -> {out}")


if __name__ == "__main__":
    main()