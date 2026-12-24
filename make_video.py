#!/usr/bin/env python3
"""Render the 1 Prompt Art promo video (720x1280, 16s, H.264 + AAC).

Creative: a blank canvas evolves as strangers' prompts arrive one by one —
a river, a sun, a tree, stars — each painted INTO the whole picture, never
erasing what came before. Text beats explain the idea; the last frame is the
call to action. Everything is drawn procedurally with PIL; the ambient audio
is synthesised in pure Python. No downloaded assets.
"""
import math
import struct
import subprocess
import wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 720, 1280, 30, 16
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp01(x):
    return max(0.0, min(1.0, x))


def fade(t, start, dur=0.7):
    return clamp01((t - start) / dur)


def blend(img, overlay, alpha):
    if alpha <= 0:
        return img
    if alpha >= 1:
        return Image.alpha_composite(img, overlay)
    a = overlay.split()[3].point(lambda v: int(v * alpha))
    overlay.putalpha(a)
    return Image.alpha_composite(img, overlay)


def centered(draw, y, text, fnt, fill, spacing=10):
    lines = text.split("\n")
    for line in lines:
        while fnt.size > 20 and draw.textbbox((0, 0), line, font=fnt)[2] > W - 64:
            fnt = ImageFont.truetype(fnt.path, fnt.size - 2)
        bbox = draw.textbbox((0, 0), line, font=fnt)
        w = bbox[2] - bbox[0]
        draw.text(((W - w) / 2 - bbox[0], y), line, font=fnt, fill=fill)
        y += (bbox[3] - bbox[1]) + spacing
    return y


def painting(t):
    """The shared canvas: elements accumulate, nothing is erased."""
    img = Image.new("RGBA", (W, H), (18, 20, 38, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # sky gradient bands
    for i in range(24):
        y0 = i * H // 24
        c = (int(lerp(18, 64, i / 24)), int(lerp(20, 52, i / 24)),
             int(lerp(38, 96, i / 24)), 255)
        d.rectangle([0, y0, W, y0 + H // 24 + 1], fill=c)
    # distant hills (always there, faint)
    d.ellipse([-260, 760, 420, 1180], fill=(38, 58, 84, 160))
    d.ellipse([300, 820, 980, 1240], fill=(30, 50, 76, 170))

    # prompt 1 (t>=2.2): "a quiet blue river through the empty corner"
    a = fade(t, 2.2, 1.6)
    if a > 0:
        river = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(river)
        pts = []
        for i in range(61):
            p = i / 60
            x = lerp(90, 640, p) + 70 * math.sin(p * 5.2)
            y = lerp(700, 1260, p)
            pts.append((x, y))
        for width, col in [(64, (46, 120, 200, 90)), (40, (64, 160, 230, 150)),
                           (18, (150, 215, 255, 200))]:
            rd.line(pts, fill=col, width=width, joint="curve")
        img = blend(img, river.filter(ImageFilter.GaussianBlur(3)), a)
        d = ImageDraw.Draw(img, "RGBA")

    # prompt 2 (t>=4.6): "warm light where it is still dark" — the sun
    a = fade(t, 4.6, 1.6)
    if a > 0:
        sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sun)
        cx, cy = 520, 330
        for r, col in [(190, (255, 190, 80, 36)), (130, (255, 205, 100, 60)),
                       (82, (255, 220, 130, 235))]:
            sd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        img = blend(img, sun.filter(ImageFilter.GaussianBlur(6)), a)
        d = ImageDraw.Draw(img, "RGBA")

    # prompt 3 (t>=7.0): "a tree that remembers every season"
    a = fade(t, 7.0, 1.6)
    if a > 0:
        tree = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        td = ImageDraw.Draw(tree)
        td.line([(180, 980), (196, 760)], fill=(96, 62, 40, 255), width=26)
        td.line([(192, 830), (110, 730)], fill=(96, 62, 40, 255), width=14)
        td.line([(194, 800), (286, 700)], fill=(96, 62, 40, 255), width=14)
        blobs = [(180, 640, 130, (70, 160, 110)), (100, 700, 86, (240, 150, 170)),
                 (268, 690, 92, (250, 180, 90)), (186, 560, 84, (120, 200, 140)),
                 (120, 600, 66, (250, 220, 120)), (256, 596, 64, (200, 140, 220))]
        for cx, cy, r, col in blobs:
            td.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (205,))
        img = blend(img, tree.filter(ImageFilter.GaussianBlur(2)), a)
        d = ImageDraw.Draw(img, "RGBA")

    # prompt 4 (t>=9.4): "stars, so the night is never empty"
    a = fade(t, 9.4, 1.6)
    if a > 0:
        stars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stars)
        seed = 7
        for i in range(90):
            seed = (seed * 1103515245 + 12345) % (2 ** 31)
            x = seed % W
            seed = (seed * 1103515245 + 12345) % (2 ** 31)
            y = seed % 560
            tw = 0.55 + 0.45 * math.sin(t * 2.4 + i * 1.7)
            r = 2 + (i % 3)
            sd.ellipse([x - r, y - r, x + r, y + r],
                       fill=(255, 246, 210, int(230 * tw)))
        img = blend(img, stars, a)
        d = ImageDraw.Draw(img, "RGBA")

    # drifting motes of paint, always
    for i in range(26):
        x = (i * 173 + t * (14 + i % 5 * 4)) % (W + 40) - 20
        y = (i * 211 + 60 * math.sin(t * 0.7 + i)) % H
        r = 3 + i % 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 42))
    return img


PROMPTS = [
    (2.2, '"a quiet blue river\nthrough the empty corner"'),
    (4.6, '"warm light where\nit is still dark"'),
    (7.0, '"a tree that remembers\nevery season"'),
    (9.4, '"stars, so the night\nis never empty"'),
]


def text_layer(t):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # top scrim for legibility
    for i in range(90):
        d.line([(0, i), (W, i)], fill=(8, 10, 24, int(150 * (1 - i / 90))))
    for i in range(160):
        d.line([(0, H - i), (W, H - i)], fill=(8, 10, 24, int(170 * (1 - i / 160))))

    white = (255, 255, 255, 255)
    gold = (255, 214, 120, 255)

    def show(start, end, draw_fn):
        a = min(fade(t, start, 0.45), 1 - fade(t, end, 0.45))
        if a <= 0:
            return
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(layer, "RGBA"))
        nonlocal_img[0] = blend(nonlocal_img[0], layer, a)

    nonlocal_img = [img]

    def hook(dd):
        centered(dd, 120, "One painting.", font(BOLD, 76), white)
        centered(dd, 212, "Everyone paints it.", font(BOLD, 60), gold)
    show(0.15, 2.05, hook)

    for start, quote in PROMPTS:
        def make(q=quote):
            def fn(dd):
                centered(dd, 96, "someone prompts:", font(REG, 34),
                         (200, 215, 255, 255))
                centered(dd, 148, q, font(BOLD, 44), white)
            return fn
        show(start, start + 2.25, make())

    def explain(dd):
        centered(dd, H - 330, "One prompt per person, per day.",
                 font(BOLD, 46), white)
        centered(dd, H - 262, "An image AI paints it into\nthe whole picture.",
                 font(REG, 42), (225, 232, 255, 255))
    show(7.2, 11.2, explain)

    def moments(dd):
        centered(dd, H - 330, "Nothing is erased.", font(BOLD, 54), gold)
        centered(dd, H - 252, "Every stage stays saved\nas its own moment.",
                 font(REG, 42), white)
    show(11.3, 13.6, moments)

    def cta(dd):
        centered(dd, 110, "Your words could be\nthe next brushstroke.",
                 font(BOLD, 54), white)
        centered(dd, H - 300, "Add your prompt today", font(BOLD, 56), gold)
        centered(dd, H - 218, "1prompt.art", font(BOLD, 64), white)
        centered(dd, H - 132, "#1PromptArt", font(REG, 40),
                 (200, 215, 255, 255))
    show(13.7, DUR + 1, cta)

    return nonlocal_img[0]


def synth_audio(path):
    sr = 44100
    notes = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]  # C E G C' G E
    frames = bytearray()
    for n in range(sr * DUR):
        t = n / sr
        idx = int(t / 2.4) % len(notes)
        local = t - int(t / 2.4) * 2.4
        env = math.exp(-local * 1.1) * min(1.0, local * 18)
        f = notes[idx]
        s = (math.sin(2 * math.pi * f * t) * 0.5
             + math.sin(2 * math.pi * f * 2 * t) * 0.16
             + math.sin(2 * math.pi * 130.81 * t) * 0.22) * env
        fade_out = min(1.0, (DUR - t) / 1.2)
        v = int(max(-1.0, min(1.0, s * 0.55 * fade_out)) * 32767)
        frames += struct.pack("<hh", v, v)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))


def main():
    synth_audio("audio.wav")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", "audio.wav",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
         "-preset", "medium", "-c:a", "aac", "-b:a", "128k",
         "-shortest", "-movflags", "+faststart", "1prompt-art.mp4"],
        stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(FPS * DUR):
        t = i / FPS
        frame = Image.alpha_composite(painting(t), text_layer(t))
        # gentle push-in
        z = 1.0 + 0.045 * (t / DUR)
        cw, ch = int(W / z), int(H / z)
        x0, y0 = (W - cw) // 2, (H - ch) // 2
        frame = frame.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H),
                                                               Image.LANCZOS)
        proc.stdin.write(frame.convert("RGBA").tobytes())
    proc.stdin.close()
    proc.wait()
    print("rendered 1prompt-art.mp4, rc =", proc.returncode)


if __name__ == "__main__":
    main()
