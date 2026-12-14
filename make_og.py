#!/usr/bin/env python3
"""Build a 1200x630 KakaoTalk-friendly OG card from the namecard photo + text."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
NAVY_TOP = (24, 39, 56)
NAVY_BOT = (36, 59, 83)
GOLD = (212, 168, 87)
GOLD_SOFT = (243, 223, 179)
WHITE = (255, 255, 255)

F = "fonts/Pretendard-%s.otf"
def font(weight, size):
    return ImageFont.truetype(F % weight, size)

# ---------- background: diagonal gradient ----------
base = Image.new("RGB", (W, H), NAVY_TOP)
d = ImageDraw.Draw(base)
for y in range(H):
    t = y / (H - 1)
    # slight diagonal blend
    for_x_shift = int(24 * t)
    c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t) for i in range(3))
    d.line([(0, y), (W, y)], fill=c)

# soft radial glow top-right
glow = Image.new("L", (W, H), 0)
gd = ImageDraw.Draw(glow)
gd.ellipse([W - 620, -380, W + 260, 340], fill=42)
glow = glow.filter(ImageFilter := __import__("PIL.ImageFilter", fromlist=["ImageFilter"]).GaussianBlur(120))
base = Image.composite(Image.new("RGB", (W, H), (58, 88, 120)), base, glow)
img = base.convert("RGBA")

# ---------- photo circle ----------
photo = Image.open("work/namecard-pages/profile_final2.jpg").convert("RGB")
D = 296                      # circle diameter
ss = 4                       # supersample
Dd = D * ss
pw, ph = photo.size
scale = max(Dd / pw, Dd / ph)          # cover
nw, nh = int(pw * scale + 0.5), int(ph * scale + 0.5)
p = photo.resize((nw, nh), Image.LANCZOS)
left = (nw - Dd) // 2
top = int((nh - Dd) * 0.20)            # object-position: center 20%
p = p.crop((left, top, left + Dd, top + Dd)).convert("RGBA")

mask = Image.new("L", (Dd, Dd), 0)
ImageDraw.Draw(mask).ellipse([0, 0, Dd - 1, Dd - 1], fill=255)
p.putalpha(mask)

cx, cy = 330, 300
# ring (gold gradient) behind photo
ring_pad, ring_w = 16 * ss, 5 * ss
ring_size = Dd + 2 * ring_pad
ring = Image.new("RGBA", (ring_size, ring_size), (0, 0, 0, 0))
rg = Image.new("L", (ring_size, ring_size), 0)
ImageDraw.Draw(rg).ellipse([0, 0, ring_size - 1, ring_size - 1], fill=255)
grad = Image.new("RGBA", (1, ring_size))
for y in range(ring_size):
    t = y / (ring_size - 1)
    grad.putpixel((0, y), tuple(int(GOLD_SOFT[i] + (GOLD[i] - GOLD_SOFT[i]) * t) for i in range(3)) + (255,))
grad = grad.resize((ring_size, ring_size))
ring.paste(grad, (0, 0), rg)
ring = ring.resize((D + 2 * ring_pad // ss, D + 2 * ring_pad // ss), Image.LANCZOS)
img.alpha_composite(ring, (cx - (D + 2 * ring_pad // ss) // 2, cy - (D + 2 * ring_pad // ss) // 2))

photo_small = p.resize((D, D), Image.LANCZOS)
img.alpha_composite(photo_small, (cx - D // 2, cy - D // 2))

dr = ImageDraw.Draw(img)

# ---------- text block ----------
X = 540
dr.text((X, 96), "마이금융파트너 · 원주지점", font=font("SemiBold", 27), fill=GOLD)

dr.text((X, 146), "박미선", font=font("Bold", 82), fill=WHITE)
name_w = dr.textlength("박미선", font=font("Bold", 82))
dr.text((X + name_w + 16, 211), "보험 FC", font=font("SemiBold", 34), fill=GOLD)

# tagline
tl = font("Medium", 29)
dr.text((X, 268), "내 보장, 제대로 알고 계신가요?", font=tl, fill=(236, 242, 248))
dr.text((X, 311), "함께 점검해 드릴게요", font=tl, fill=(236, 242, 248))

# divider
dr.line([(X, 382), (X + 606, 382)], fill=(212, 168, 87, 110), width=2)

# phone
dr.text((X, 404), "010-6414-4691", font=font("Bold", 40), fill=WHITE)
dr.text((X, 462), "전화 · 카톡 상담 환영", font=font("Medium", 24), fill=(196, 208, 222))

# gold pill
px0, py0, px1, py1 = X, 512, X + 396, 574
pill = Image.new("RGBA", (px1 - px0, py1 - py0), (0, 0, 0, 0))
ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, pill.height - 1], radius=31,
                                       fill=(232, 198, 128, 255))
img.alpha_composite(pill, (px0, py0))
dr.text((px0 + 34, py0 + 13), "1분 보장 자가진단 하러 가기 →", font=font("Bold", 27), fill=(34, 48, 63))

# footer brand line on photo side
dr.text((cx - 118, 500), "사원코드  MF00237", font=font("Medium", 22), fill=(178, 192, 208))

img.convert("RGB").save("work/namecard-pages/og-card.png", optimize=True)
print("saved")
