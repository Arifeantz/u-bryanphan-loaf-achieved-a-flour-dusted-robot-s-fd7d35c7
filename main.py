#!/usr/bin/env python3
"""Biscuit-9's First Loaf - a flour-dusted kitchen robot hoists its sourdough.

Procedural Pillow illustration, rendered at 2x and downscaled for soft,
warm, animated-film edges. Writes one 1024x1024 PNG to /output/entry.png
(or a path given as argv[1], for local checks).
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersample factor
W = H = 1024 * S
random.seed(9)             # Biscuit-9: every crumb lands the same way


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def font(size, bold=True):
    names = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, int(sc(size)))
    return ImageFont.load_default()


def vgrad(img, top, bottom, y0=0, y1=1024):
    d = ImageDraw.Draw(img)
    for y in range(int(sc(y0)), int(sc(y1))):
        t = (y - sc(y0)) / max(1, sc(y1) - sc(y0))
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, t) + (255,))


def soft_ellipse(base, cx, cy, rx, ry, color, blur=18):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                                  fill=color)
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(blur))))


def blob(base, cx, cy, r, color, blur=10, squash=0.78):
    soft_ellipse(base, cx, cy, r, r * squash, color, blur)


def thick_line(d, pts, width, color):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.line(p, fill=color, width=int(sc(width)), joint="curve")
    for x, y in (p[0], p[-1]):
        r = sc(width) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def shade_ellipse(d, cx, cy, rx, ry, light, dark, outline=None, ow=5):
    """Fake 3D volume: concentric ellipses drifting toward the light."""
    steps = 26
    for i in range(steps, -1, -1):
        t = i / steps
        ox, oy = -rx * 0.34 * (1 - t), -ry * 0.40 * (1 - t)
        d.ellipse(box(cx - rx * t + ox, cy - ry * t + oy,
                      cx + rx * t + ox, cy + ry * t + oy),
                  fill=lerp(light, dark, t) + (255,))
    if outline:
        d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                  outline=outline + (255,), width=int(sc(ow)))


def kitchen(img):
    d = ImageDraw.Draw(img)
    vgrad(img, (250, 226, 183), (243, 196, 143), 0, 800)
    # sunlit window, left
    d.rounded_rectangle(box(56, 92, 300, 430), radius=sc(26),
                        fill=(255, 244, 205, 255), outline=(176, 116, 72, 255),
                        width=int(sc(10)))
    d.line([sc(178), sc(96), sc(178), sc(426)], fill=(196, 138, 88, 255),
           width=int(sc(8)))
    d.line([sc(60), sc(262), sc(296), sc(262)], fill=(196, 138, 88, 255),
           width=int(sc(8)))
    d.ellipse(box(96, 132, 184, 220), fill=(255, 214, 110, 255))   # sun
    d.ellipse(box(112, 148, 168, 204), fill=(255, 228, 150, 255))
    for x, y, r in ((120, 340, 30), (218, 360, 24), (248, 158, 20)):
        d.ellipse(box(x - r, y - r * 0.55, x + r, y + r * 0.55),
                  fill=(255, 253, 244, 235))                       # clouds
    # warm light spilling across the room
    ray = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ray).polygon(
        [(sc(90), sc(430)), (sc(300), sc(430)), (sc(760), sc(860)),
         (sc(330), sc(880))], fill=(255, 226, 150, 62))
    img.alpha_composite(ray.filter(ImageFilter.GaussianBlur(sc(26))))
    d = ImageDraw.Draw(img)
    # shelf with jars, right (kept quiet, low contrast)
    d.rounded_rectangle(box(706, 252, 968, 272), radius=sc(8),
                        fill=(178, 118, 74, 255))
    for x, w, h, c in ((726, 52, 84, (214, 158, 104)), (792, 44, 66, (196, 140, 96)),
                       (850, 58, 96, (222, 170, 112)), (920, 40, 58, (202, 146, 100))):
        d.rounded_rectangle(box(x, 252 - h, x + w, 252), radius=sc(12),
                            fill=c + (255,))
        d.rounded_rectangle(box(x + 4, 252 - h - 12, x + w - 4, 252 - h + 4),
                            radius=sc(6), fill=(150, 96, 58, 255))
    # hanging utensils silhouettes
    for x in (742, 812, 882):
        thick_line(d, [(x, 300), (x, 356)], 7, (172, 112, 70, 200))
    d.ellipse(box(722, 352, 762, 398), fill=(190, 128, 80, 200))       # ladle
    d.rounded_rectangle(box(796, 352, 828, 404), radius=sc(8),
                        fill=(190, 128, 80, 200))                       # spatula
    d.ellipse(box(856, 350, 908, 402), outline=(178, 118, 74, 210),
              width=int(sc(9)))                                         # whisk ring
    # bunting across the top
    cols = [(232, 122, 96), (244, 183, 102), (140, 188, 150), (238, 150, 140)]
    pts = [(40 + i * 52, 44 + 26 * math.sin(i / 18 * math.pi)) for i in range(19)]
    thick_line(d, pts, 4, (160, 104, 66, 255))
    for i in range(18):
        x, y = pts[i]
        d.polygon([(sc(x + 4), sc(y + 2)), (sc(x + 44), sc(y + 6)),
                   (sc(x + 24), sc(y + 48))], fill=cols[i % 4] + (235,))
    # wooden floor
    vgrad(img, (196, 132, 82), (158, 100, 60), 800, 1024)
    d = ImageDraw.Draw(img)
    for y in (856, 912, 968):
        d.line([(0, sc(y)), (W, sc(y))], fill=(140, 88, 52, 160),
               width=int(sc(4)))
    for x in range(90, 1024, 180):
        d.line([sc(x), sc(800), sc(x - 60), sc(1024)], fill=(140, 88, 52, 110),
               width=int(sc(4)))


def chalkboard(img):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box(756, 470, 976, 612), radius=sc(16),
                        fill=(86, 104, 92, 255), outline=(150, 98, 60, 255),
                        width=int(sc(10)))
    d.text((sc(866), sc(514)), "LOAF #1", font=font(42), anchor="mm",
           fill=(255, 250, 235, 255))
    d.text((sc(866), sc(566)), "do not drop!", font=font(27), anchor="mm",
           fill=(235, 240, 225, 230))


def flour_bag(img):
    """The opponent. It won. Spilled bag, left of the robot."""
    soft_ellipse(img, 196, 928, 150, 30, (90, 55, 30, 90), 16)
    d = ImageDraw.Draw(img)
    # spilled flour puddle + paw prints trailing to the robot
    blob(img, 312, 958, 58, (255, 252, 244, 205), 6)
    blob(img, 224, 944, 46, (255, 253, 247, 215), 6)
    for x, y, a in ((392, 962, -20), (448, 930, 15), (398, 900, -10)):
        for dx, dy in ((0, 0), (-16, -14), (2, -20), (18, -13)):
            d.ellipse(box(x + dx - 9, y + dy - 11, x + dx + 9, y + dy + 11),
                      fill=(255, 253, 247, 200))
    # tipped-over bag
    shade_ellipse(d, 168, 856, 96, 78, (240, 214, 168), (196, 158, 108),
                  outline=(150, 108, 66), ow=5)
    d.polygon([(sc(96), sc(812)), (sc(150), sc(770)), (sc(196), sc(806)),
               (sc(150), sc(830))], fill=(232, 200, 150, 255),
              outline=(150, 108, 66, 255))
    blob(img, 150, 800, 40, (255, 253, 247, 245), 6)           # flour bursting out
    f = font(30)
    d.text((sc(168), sc(852)), "FLOUR", font=f, anchor="mm",
           fill=(146, 96, 54, 255))
    d.text((sc(168), sc(888)), "5 kg", font=font(24), anchor="mm",
           fill=(160, 110, 66, 255))


CREAM_L, CREAM_D = (255, 246, 226), (232, 196, 152)
MINT_L, MINT_D = (168, 216, 196), (104, 166, 148)
INK = (74, 52, 44)


def limb(d, pts, w=34):
    thick_line(d, pts, w + 10, INK + (255,))
    thick_line(d, pts, w, MINT_D + (255,))
    thick_line(d, [(x - 5, y - 6) for x, y in pts], w * 0.42, MINT_L + (255,))


def robot(img):
    d = ImageDraw.Draw(img)
    soft_ellipse(img, 512, 952, 215, 36, (90, 55, 30, 110), 16)
    # wobbling legs: knees knocked inward under the loaf's mighty weight
    limb(d, [(452, 828), (428, 888), (440, 938)], 36)
    limb(d, [(572, 828), (598, 886), (586, 938)], 36)
    for cx in (436, 590):                                     # shoes
        shade_ellipse(d, cx, 946, 56, 24, (244, 138, 104), (196, 84, 62),
                      outline=INK, ow=5)
        blob(img, cx - 14, 938, 20, (255, 253, 247, 220), 5)  # flour on shoes
    for x, y in ((392, 872), (640, 862)):                     # wobble marks
        for k in range(3):
            d.arc(box(x - 16 - k * 13, y - 26 - k * 10, x + 16 + k * 13,
                      y + 26 + k * 10), start=300, end=60,
                  fill=(150, 96, 58, 170), width=int(sc(5)))
    # arms hoisting overhead (behind body, hands reach the board)
    limb(d, [(408, 668), (318, 512), (336, 314)], 34)
    limb(d, [(616, 668), (710, 520), (688, 320)], 34)
    # plump body, chest puffed with pride
    shade_ellipse(d, 512, 728, 158, 142, MINT_L, MINT_D, outline=INK, ow=6)
    # apron: white, and it has seen things
    d.rounded_rectangle(box(420, 646, 604, 856), radius=sc(46),
                        fill=(255, 250, 238, 255), outline=INK + (255,),
                        width=int(sc(5)))
    d.rounded_rectangle(box(420, 646, 604, 700), radius=sc(26),
                        fill=(252, 240, 216, 255))
    thick_line(d, [(448, 646), (470, 600)], 12, (255, 250, 238, 255))
    thick_line(d, [(576, 646), (554, 600)], 12, (255, 250, 238, 255))
    for x, y, r in ((462, 776, 26), (562, 822, 30), (452, 832, 20)):
        blob(img, x, y, r, (255, 255, 252, 200), 6)           # flour splotches
    d = ImageDraw.Draw(img)
    # pocket + name tag: BISCUIT-9, reporting for duty
    d.rounded_rectangle(box(466, 786, 558, 848), radius=sc(14),
                        outline=(206, 170, 128, 255), width=int(sc(5)))
    d.rounded_rectangle(box(438, 712, 586, 752), radius=sc(12),
                        fill=(244, 183, 102, 255), outline=INK + (255,),
                        width=int(sc(4)))
    d.text((sc(512), sc(733)), "BISCUIT-9", font=font(26), anchor="mm",
           fill=(96, 58, 36, 255))
    # red neckerchief
    d.polygon([(sc(452), sc(612)), (sc(572), sc(612)), (sc(512), sc(680))],
              fill=(226, 92, 78, 255), outline=INK + (255,))
    blob(img, 512, 622, 17, (240, 116, 98, 255), 3)
    d = ImageDraw.Draw(img)
    # ear knobs + antenna
    for cx in (330, 694):
        shade_ellipse(d, cx, 492, 34, 44, (244, 183, 102), (206, 128, 70),
                      outline=INK, ow=5)
    thick_line(d, [(512, 336), (540, 306), (578, 302)], 9, INK + (255,))
    shade_ellipse(d, 592, 302, 17, 17, (255, 196, 110), (232, 130, 70),
                  outline=INK, ow=4)
    # big head, centre of the joke
    shade_ellipse(d, 512, 478, 196, 168, CREAM_L, CREAM_D, outline=INK, ow=7)
    # face screen
    d.rounded_rectangle(box(376, 392, 648, 584), radius=sc(84),
                        fill=(52, 72, 78, 255), outline=(110, 82, 62, 255),
                        width=int(sc(6)))
    blob(img, 452, 436, 74, (140, 190, 190, 70), 24)          # screen sheen
    d = ImageDraw.Draw(img)
    # LEFT eye: wide, glowing, hopeful
    soft_ellipse(img, 452, 486, 46, 52, (255, 196, 90, 120), 20)
    d = ImageDraw.Draw(img)
    shade_ellipse(d, 452, 486, 34, 42, (255, 236, 170), (250, 176, 76))
    d.ellipse(box(440, 458, 464, 486), fill=(255, 255, 246, 255))
    # RIGHT eye: squinting with pride (a happy > shape, glowing)
    soft_ellipse(img, 580, 488, 48, 40, (255, 196, 90, 110), 18)
    d = ImageDraw.Draw(img)
    thick_line(d, [(548, 462), (606, 490), (548, 518)], 17, (255, 214, 120, 255))
    thick_line(d, [(548, 462), (606, 490), (548, 518)], 8, (255, 246, 210, 255))
    # raised proud brows
    thick_line(d, [(414, 428), (452, 414), (490, 428)], 10, (255, 214, 140, 255))
    thick_line(d, [(544, 424), (580, 410), (614, 426)], 10, (255, 214, 140, 255))
    # rosy cheeks + tiny open proud smile
    blob(img, 410, 540, 30, (250, 150, 130, 190), 12)
    blob(img, 618, 540, 30, (250, 150, 130, 190), 12)
    d = ImageDraw.Draw(img)
    d.pieslice(box(478, 512, 550, 584), start=15, end=165,
               fill=(255, 214, 140, 255))
    d.pieslice(box(490, 524, 538, 572), start=15, end=165,
               fill=(146, 74, 62, 255))
    # flour dusted over the head: the fight, lost (small bright dabs)
    for x, y, r in ((404, 386, 19), (624, 402, 16), (512, 340, 23),
                    (348, 520, 16), (672, 540, 15), (452, 602, 18),
                    (592, 610, 15), (428, 334, 16)):
        blob(img, x, y, r, (255, 255, 252, 248), 3)
    d = ImageDraw.Draw(img)
    # hands gripping the board (drawn last, over the loaf)
    return [(336, 306), (688, 312)]


def loaf_and_board(img):
    """The trophy: hilariously lopsided, leaning, one side drooping."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # wooden board, hoisted clear above the head
    d.rounded_rectangle(box(206, 272, 818, 316), radius=sc(18),
                        fill=(178, 118, 68, 255), outline=INK + (255,),
                        width=int(sc(6)))
    d.line([sc(228), sc(294), sc(796), sc(294)], fill=(140, 88, 48, 220),
           width=int(sc(4)))
    blob(layer, 292, 288, 30, (255, 253, 247, 210), 5)        # flour on board
    d = ImageDraw.Draw(layer)
    # loaf body: tall proud dome on the left, sagging off to the right
    pts = []
    for i in range(41):                                       # top crust curve
        t = i / 40
        x = 296 + t * 436
        y = 278 - 172 * math.sin(math.pi * (0.12 + 0.72 * t)) * (1 - 0.40 * t)
        pts.append((sc(x), sc(y)))
    pts += [(sc(740), sc(278)), (sc(296), sc(278))]
    d.polygon(pts, fill=(222, 156, 84, 255), outline=INK + (255,))
    # crust shading: golden gradient clipped to the loaf
    crust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(crust)
    for i in range(90):
        t = i / 90
        y = 100 + t * 182
        cd.line([(0, sc(y)), (W, sc(y))], fill=lerp((246, 196, 118),
                (196, 118, 56), t) + (255,), width=int(sc(3)))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    layer.paste(crust, (0, 0), mask)
    d = ImageDraw.Draw(layer)
    d.line(pts[:41], fill=INK + (255,), width=int(sc(6)), joint="curve")
    # drooping right side spilling over the board edge, with a drip
    shade_ellipse(d, 706, 262, 54, 58, (240, 186, 108), (202, 128, 62),
                  outline=INK, ow=5)
    shade_ellipse(d, 748, 326, 23, 36, (240, 186, 108), (202, 128, 62),
                  outline=INK, ow=5)
    # scored slashes opening pale along the crown, tucked into the crust
    for cx, cy, a in ((398, 178, -22), (486, 156, -8), (568, 170, 8),
                      (642, 206, 22)):
        slash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(slash)
        sd.ellipse(box(cx - 44, cy - 11, cx + 44, cy + 11),
                   fill=(250, 224, 172, 255), outline=(170, 104, 50, 255),
                   width=int(sc(4)))
        layer.alpha_composite(slash.rotate(a, center=(sc(cx), sc(cy)),
                                           resample=Image.BICUBIC))
    d = ImageDraw.Draw(layer)
    # flour dusting on the crust + a few heroic sparkles
    for x, y, r in ((362, 216, 24), (522, 196, 27), (660, 240, 20)):
        blob(layer, x, y, r, (255, 253, 246, 150), 8)
    d = ImageDraw.Draw(layer)
    for cx, cy, r in ((258, 168, 20), (784, 196, 16), (724, 112, 13)):
        d.polygon([(sc(cx), sc(cy - r)), (sc(cx + r * 0.28), sc(cy - r * 0.28)),
                   (sc(cx + r), sc(cy)), (sc(cx + r * 0.28), sc(cy + r * 0.28)),
                   (sc(cx), sc(cy + r)), (sc(cx - r * 0.28), sc(cy + r * 0.28)),
                   (sc(cx - r), sc(cy)), (sc(cx - r * 0.28), sc(cy - r * 0.28))],
                  fill=(255, 226, 140, 255), outline=(214, 150, 70, 255))
    # whole trophy tilts: it might slide off. It will not. Probably.
    img.alpha_composite(layer.rotate(6, center=(sc(512), sc(294)),
                                     resample=Image.BICUBIC))


def dust_and_hands(img, hands):
    # flour cloud puffs drifting off the hero
    for x, y, r in ((252, 452, 30), (782, 440, 27), (292, 622, 23),
                    (748, 646, 21)):
        blob(img, x, y, r, (255, 253, 247, 130), 13)
    d = ImageDraw.Draw(img)
    for cx, cy in hands:                                      # mitten hands
        shade_ellipse(d, cx, cy, 40, 34, CREAM_L, CREAM_D, outline=INK, ow=5)
        for dx in (-18, 0, 18):
            thick_line(d, [(cx + dx, cy - 26), (cx + dx, cy - 6)], 6,
                       (206, 170, 128, 255))
        blob(img, cx - 8, cy - 12, 20, (255, 255, 252, 220), 5)
    # stray flour specks in the warm air
    d = ImageDraw.Draw(img)
    for _ in range(90):
        x, y = random.uniform(60, 964), random.uniform(120, 900)
        r = random.uniform(2, 5)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 252, 240, 150))


def main():
    img = Image.new("RGBA", (W, H), (250, 226, 183, 255))
    kitchen(img)
    chalkboard(img)
    flour_bag(img)
    hands = robot(img)
    loaf_and_board(img)
    dust_and_hands(img, hands)
    # gentle warm vignette
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse(box(-260, -260, 1284, 1284), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(190)))
    dark = Image.new("RGBA", (W, H), (96, 52, 28, 255))
    img.paste(dark, (0, 0), Image.eval(vig, lambda v: int((255 - v) * 0.34)))
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    path = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    out.save(path, "PNG", optimize=True)
    print(path, out.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
