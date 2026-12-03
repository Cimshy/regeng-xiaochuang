from PIL import Image, ImageDraw, ImageFilter

S = 512
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

# 圆角底
bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(bg)
d.rounded_rectangle([8, 8, S - 8, S - 8], radius=112, fill=(9, 9, 16, 255))
d.rounded_rectangle([8, 8, S - 8, S - 8], radius=112, outline=(255, 46, 136, 180), width=5)
img.alpha_composite(bg)

# 霓虹圆环（手动渐变：品红 -> 紫 -> 青）
ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
rd = ImageDraw.Draw(ring)
cx, cy, r, w = S // 2, S // 2, 150, 14
steps = 220
import math

for i in range(steps):
    a0 = 360 / steps * i
    a1 = a0 + 360 / steps + 1.2
    t = i / steps
    # 三段渐变
    if t < 0.34:
        k = t / 0.34
        c = (int(255 + (139 - 255) * k), int(46 + (92 - 46) * k), int(136 + (246 - 136) * k))
    elif t < 0.67:
        k = (t - 0.34) / 0.33
        c = (int(139 + (34 - 139) * k), int(92 + (211 - 92) * k), int(246 + (238 - 246) * k))
    else:
        k = (t - 0.67) / 0.33
        c = (int(34 + (198 - 34) * k), int(211 + (255 - 211) * k), int(238 + (61 - 238) * k))
    rd.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=c + (255,), width=w)
ring = ring.filter(ImageFilter.GaussianBlur(0.6))
img.alpha_composite(ring)

# 外发光
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(180, 120, 255, 160), width=22)
glow = glow.filter(ImageFilter.GaussianBlur(26))
img.alpha_composite(glow)

# 中央故障条（三条错位白/亮色横条，模拟 glitch）
bars = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(bars)
bd.rounded_rectangle([150, 208, 362, 232], radius=10, fill=(244, 244, 248, 255))
bd.rounded_rectangle([176, 248, 340, 272], radius=10, fill=(198, 255, 61, 255))
bd.rounded_rectangle([150, 288, 316, 312], radius=10, fill=(34, 211, 238, 255))
img.alpha_composite(bars)

# 整体轻微外发光叠加
halo = img.filter(ImageFilter.GaussianBlur(18))
out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
out.alpha_composite(halo)
out.alpha_composite(img)

out.save("icon.png")
out.save("icon.ico", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print("icon ok")
