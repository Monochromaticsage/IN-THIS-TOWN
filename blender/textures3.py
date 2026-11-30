"""Textures for the 'paid for being unlucky' story (phone screens, lottery ticket, scanner monitor).
usage: python textures3.py   -> writes tex/phone_*.png, tex/ticket.png, tex/scan.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
W, H = 720, 1280      # phone screens are exactly 9:16 so a full-frame push-in shows nothing but the screen


def font(p, s):
    return ImageFont.truetype(p, s)


def grad(top, bot, w=W, h=H):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return im, d


def ctext(d, y, s, f, fill, w=W):
    tw = d.textlength(s, font=f)
    d.text(((w - tw) / 2, y), s, font=f, fill=fill)


def status_bar(d):
    d.text((44, 26), "9:41", font=font(BOLD, 34), fill=(255, 255, 255))
    for i in range(4):
        d.rectangle([W - 190 + i * 16, 52 - i * 8, W - 180 + i * 16, 60], fill=(255, 255, 255))
    d.rounded_rectangle([W - 112, 30, W - 50, 60], 8, outline=(255, 255, 255), width=4)
    d.rectangle([W - 106, 36, W - 66, 54], fill=(255, 255, 255))


def bank_header(d, y=96):
    d.rounded_rectangle([40, y, W - 40, y + 120], 30, fill=(255, 255, 255))
    d.ellipse([62, y + 18, 146, y + 102], fill=(255, 196, 0))
    ctext(d, y + 26, "$", font(BLACK, 56), (40, 90, 30), w=208)
    d.text((168, y + 22), "BANK OF BAD LUCK", font=font(BLACK, 38), fill=(30, 60, 40))
    d.text((168, y + 68), "Payment received", font=font(BOLD, 30), fill=(90, 120, 100))


def pay_screen(name, amount, line1, line2, top=(30, 190, 110), bot=(10, 110, 70), size=200):
    im, d = grad(top, bot)
    status_bar(d)
    bank_header(d)
    d.ellipse([W / 2 - 150, 330, W / 2 + 150, 630], fill=(255, 255, 255))
    d.line([(W / 2 - 75, 485), (W / 2 - 15, 545), (W / 2 + 85, 420)], fill=(30, 170, 90), width=34, joint="curve")
    f = font(BLACK, size)
    while d.textlength(amount, font=f) > W - 60:
        size -= 8
        f = font(BLACK, size)
    ctext(d, 680, amount, f, (255, 255, 255))
    ctext(d, 700 + size, line1, font(BLACK, 54), (255, 240, 150))
    ctext(d, 780 + size, line2, font(BOLD, 40), (220, 255, 230))
    d.rounded_rectangle([90, H - 170, W - 90, H - 80], 45, fill=(255, 255, 255))
    ctext(d, H - 152, "COLLECT", font(BLACK, 46), (20, 130, 70))
    im.save(os.path.join(TEX, name))


def msg_screen():
    im, d = grad((40, 50, 120), (20, 20, 60))
    status_bar(d)
    bank_header(d)
    d.rounded_rectangle([40, 270, W - 40, 1000], 40, fill=(255, 255, 255))
    y = 310
    for s, f, c in (("Congratulations,", font(BLACK, 58), (30, 30, 60)), ("Ruby!", font(BLACK, 84), (220, 50, 120)),
                    ("You have", font(BOLD, 44), (60, 60, 90)), ("PERFECT LUCK", font(BLACK, 66), (30, 150, 80)),
                    ("in a town that pays", font(BOLD, 44), (60, 60, 90)), ("for bad luck.", font(BOLD, 44), (60, 60, 90)),
                    ("Unluckiest thing", font(BLACK, 48), (200, 60, 40)), ("in history!", font(BLACK, 48), (200, 60, 40))):
        ctext(d, y, s, f, c)
        y += f.size + 22
    d.rounded_rectangle([60, 1040, W - 60, 1200], 40, fill=(255, 196, 0))
    fs = 76
    while d.textlength("+$1,000,000,000", font=font(BLACK, fs)) > W - 160:
        fs -= 2
    ctext(d, 1120 - fs * 0.6, "+$1,000,000,000", font(BLACK, fs), (40, 70, 20))
    im.save(os.path.join(TEX, "phone_msg.png"))


def zero_screen():
    im, d = grad((120, 120, 130), (60, 60, 70))
    status_bar(d)
    bank_header(d)
    ctext(d, 420, "$0", font(BLACK, 300), (255, 255, 255))
    ctext(d, 790, "No bad luck", font(BLACK, 62), (255, 210, 210))
    ctext(d, 870, "detected", font(BLACK, 62), (255, 210, 210))
    im.save(os.path.join(TEX, "phone_zero.png"))


def ticket():
    w, h = 1000, 520
    im, d = grad((255, 236, 140), (255, 190, 60), w, h)
    d.rectangle([12, 12, w - 12, h - 12], outline=(200, 40, 60), width=10)
    ctext(d, 30, "LUCKY LOTTO", font(BLACK, 86), (200, 40, 60), w=w)
    for i, n in enumerate(("7", "7", "7")):
        x = 120 + i * 270
        d.ellipse([x, 150, x + 220, 370], fill=(255, 255, 255), outline=(200, 40, 60), width=8)
        ctext(d, 170, n, font(BLACK, 150), (30, 30, 30), w=2 * x + 220)
    d.rounded_rectangle([140, 390, w - 140, 500], 30, fill=(40, 170, 80))
    ctext(d, 395, "JACKPOT!", font(BLACK, 90), (255, 255, 255), w=w)
    im.save(os.path.join(TEX, "ticket.png"))


def scan():
    w, h = 960, 600
    im, d = grad((20, 40, 70), (10, 20, 40), w, h)
    d.text((40, 30), "BAD LUCK SCANNER 3000", font=font(BLACK, 54), fill=(120, 220, 255))
    d.text((40, 110), "SUBJECT: RUBY", font=font(BOLD, 44), fill=(220, 230, 255))
    d.rounded_rectangle([40, 200, w - 40, 260], 20, outline=(120, 220, 255), width=5)
    ctext(d, 262, "0%", font(BLACK, 200), (255, 90, 90), w=w)
    ctext(d, 515, "BAD LUCK FOUND", font(BLACK, 50), (255, 200, 200), w=w)
    im.save(os.path.join(TEX, "scan.png"))


if __name__ == "__main__":
    pay_screen("phone_pay100.png", "+$100", "BAD LUCK PAYMENT", "Oops happens. We pay.")
    pay_screen("phone_10k.png", "+$10,000", "PHONE IN TOILET", "Splash bonus!", size=170)
    msg_screen()
    zero_screen()
    ticket()
    scan()
    print("ok")
