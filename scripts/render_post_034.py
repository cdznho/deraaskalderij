from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "sources" / "034-antwerpen-chinese-drones.jpg"
OUT = ROOT / "assets" / "posts" / "034-antwerpen-chinese-drones.png"

W, H = 1080, 1350
INK = "#111111"
PAPER = "#F5F0E6"
ORANGE = "#F15A24"
YELLOW = "#F2C94C"
WHITE = "#FFFFFF"
MUTED = "#D8D1C4"
BLUE = "#2F4858"

GEORGIA_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
ARIAL_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

if not os.path.exists(GEORGIA_BOLD):
    GEORGIA_BOLD = "/usr/share/fonts/truetype/sand-box/google/Gelasio/Gelasio-VariableFont_wght.ttf"
    ARIAL = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
    ARIAL_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
STAR_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    face = ImageFont.truetype(path, size)
    if "Gelasio" in path:
        face.set_variation_by_name("Bold")
    return face


def cover_crop(img, size, vertical_focus=0.5, horizontal_focus=0.5):
    src_w, src_h = img.size
    dst_w, dst_h = size
    scale = max(dst_w / src_w, dst_h / src_h)
    resized = img.resize((round(src_w * scale), round(src_h * scale)), Image.LANCZOS)
    left = round((resized.width - dst_w) * horizontal_focus)
    top = round((resized.height - dst_h) * vertical_focus)
    return resized.crop((left, top, left + dst_w, top + dst_h))


def contain_fit(img, size):
    src_w, src_h = img.size
    dst_w, dst_h = size
    scale = min(dst_w / src_w, dst_h / src_h)
    return img.resize((round(src_w * scale), round(src_h * scale)), Image.LANCZOS)


def wrap(draw, text, face, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if draw.textbbox((0, 0), candidate, font=face)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def headline_font(draw, text):
    for size in (58, 54, 50, 48, 46, 44):
        face = font(GEORGIA_BOLD, size)
        lines = wrap(draw, text, face, 940)
        if len(lines) <= 3:
            return face, lines, int(size * 1.18)
    face = font(GEORGIA_BOLD, 40)
    return face, wrap(draw, text, face, 940), 48


def draw_logo(draw, x, y, scale=1.0):
    r = int(42 * scale)
    cx, cy = x + r, y + r
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PAPER, outline=INK, width=max(3, int(5 * scale)))
    draw.ellipse((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), outline=INK, width=max(1, int(2 * scale)))
    face = font(GEORGIA_BOLD, int(36 * scale))
    bbox = draw.textbbox((0, 0), "DR", font=face)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1] - 2), "DR", font=face, fill=INK)


def draw_stamp(draw):
    tag_font = font(ARIAL_BOLD, 20)
    tag_text = "VEILIGHEID"
    tw = draw.textbbox((0, 0), tag_text, font=tag_font)[2]
    draw.rectangle((70, 725, 70 + tw + 44, 765), fill=ORANGE)
    draw.text((92, 733), tag_text, font=tag_font, fill=INK)

    sub_font = font(ARIAL_BOLD, 24)
    sub_text = "7,5 MILJOEN EURO"
    sw = draw.textbbox((0, 0), sub_text, font=sub_font)[2]
    box_left = 1010 - sw - 48
    draw.rectangle((box_left, 725, 1010, 779), fill=(17, 17, 17, 225))
    draw.text((box_left + 24, 739), sub_text, font=sub_font, fill=PAPER)


def main():
    base = Image.open(SRC).convert("RGB")
    base = ImageEnhance.Color(base).enhance(1.06)
    base = ImageEnhance.Contrast(base).enhance(1.08)
    base = base.filter(ImageFilter.UnsharpMask(radius=1.0, percent=115, threshold=3))

    img = cover_crop(base, (W, H), vertical_focus=0.5, horizontal_focus=0.5)
    img = img.filter(ImageFilter.GaussianBlur(radius=7))
    img = ImageEnhance.Brightness(img).enhance(0.55)
    draw = ImageDraw.Draw(img, "RGBA")

    draw.rectangle((0, 0, W, 152), fill=(17, 17, 17, 255))
    draw.rectangle((0, 152, W, 820), fill=(0, 0, 0, 42))
    draw.rectangle((0, 820, W, H), fill=(17, 17, 17, 245))

    hero = contain_fit(base, (910, 520))
    px = (W - hero.width) // 2
    py = 176
    img.paste(hero, (px, py))
    draw.rectangle((px, py, px + hero.width, py + hero.height), outline=PAPER, width=6)
    draw.rectangle((0, 700, W, 820), fill=(0, 0, 0, 76))

    draw.text((70, 58), "BINNENLAND", font=font(ARIAL_BOLD, 32), fill=WHITE)
    draw.ellipse((980, 58, 1018, 96), fill=ORANGE)
    draw_stamp(draw)

    headline = 'Antwerpse politie koopt Chinese drones voor 7,5 miljoen: "Peking kijkt gratis mee, dat spaart een halve nachtploeg uit"'
    face, lines, spacing = headline_font(draw, headline)
    y = 864
    for line in lines:
        draw.text((70, y), line, font=face, fill=PAPER)
        y += spacing

    draw.line((70, y + 20, 1010, y + 20), fill=ORANGE, width=5)
    deck_font = font(ARIAL, 28)
    deck = "Defensie vindt de toestellen te riskant, maar de verzonnen dienst Slimme Besparingen spreekt van een win-win met tijdsverschil."
    deck_y = y + 54
    for line in wrap(draw, deck, deck_font, 790):
        draw.text((70, deck_y), line, font=deck_font, fill=MUTED)
        deck_y += 34

    draw_logo(draw, 900, 1222, 0.88)
    draw.text((70, 1282), "DE RAASKALDERIJ", font=font(ARIAL_BOLD, 23), fill=PAPER)
    draw.text((70, 1314), "Ambachtelijk geraas sinds 1836", font=font(ARIAL, 22), fill=MUTED)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=96)
    print(OUT)


if __name__ == "__main__":
    main()
