"""Full-width motion panels. Body copy lives in the README for native scaling."""
import math

from .design import Card


def panel(design, title, accent, height):
    card = Card(design, title, height, accent, panel=False)
    field = card.gradient("night", [("0%", "#090e21", 1), ("100%", "#191741", 1)])
    glow = card.gradient("light", [("0%", accent, .32), ("100%", accent, 0)], radial=True)
    card.rect(1, 1, 878, height - 2, field, 24, "border")
    card.shape("ellipse", cx=665, cy=height/2, rx=210, ry=height/2, fill=glow)
    return card


def banner(design, profile, phase=None):
    card = panel(design, profile["name"], "violet", 326)
    card.tag(profile["role"], 42, 70, "mint")
    card.text(profile["name"], 40, 151, 47, weight=700)
    card.text("Builder · Problem solver", 42, 205, 25, "secondary")
    card.text("@" + profile["github"], 42, 271, 20, "violet", mono=True)

    # Show a debounced prefix lookup, with the complete result as the still.
    progress = 0.85 if phase is None else phase
    prefix = "lap"[:min(3, 1 + int(progress * 10))]
    card.rect(469, 38, 373, 250, "background", 20, "border")
    card.tag("Search typeahead", 495, 78, "violet")
    card.rect(493, 99, 325, 56, "raised", 12, "blue")
    card.shape("circle", cx=521, cy=124, r=9, stroke="blue", stroke_width=3, fill="none")
    card.shape("path", d="M528 131 l8 8", stroke="blue", stroke_width=3)
    card.text(prefix, 554, 136, 26, mono=True)
    if progress < .32:
        card.rect(556 + len(prefix)*16, 113, 2, 28, "mint")
    card.text("API", 496, 195, 18, "blue", 700)
    card.text("Cache", 816, 195, 18, "mint", 700, anchor="end")
    card.line(546, 189, 738, 189, "#506185")
    if .32 <= progress < .68:
        leg = (progress - .32) / .18
        x = round(546 + 192 * (1 - abs(1-leg)))
        color = "blue" if leg < 1 else "mint"
        card.shape("circle", cx=x, cy=189, r=12, fill=color, opacity=.24)
        card.shape("circle", cx=x, cy=189, r=5, fill=color)
    if progress >= .68:
        card.rect(493, 215, 325, 51, "#103138", 11)
        card.text("lap", 512, 249, 25, "mint", 700, mono=True)
        card.text("top", 557, 249, 25, "ink", mono=True)
        card.shape("path", d="M787 231 v13 h-17 l6 -6 m-6 6 l6 6", stroke="mint",
                   fill="none", stroke_width=2.5, stroke_linejoin="round")
    else:
        card.text("Typing…" if progress < .32 else "Finding matches…", 510, 248, 21, "muted")
    return card


def showcase(design, item, phase=0):
    slug = item["id"]
    accent = {"dock":"mint", "aether":"blue", "taskboard":"gold", "signal":"rose"}[slug]
    card = panel(design, item["name"], accent, 206)
    card.tag(item["category"], 38, 74)
    card.text(item["name"], 36, 137, 36, weight=700)
    t = math.tau * phase
    if slug == "dock":
        card.rect(460, 90, 382, 72, "#283458", 22, "#697aab")
        for i, color in enumerate(("blue", "mint", "violet", "rose", "gold", "blue")):
            lift = math.exp(-1.6 * (i - 2.5 + 2.5 * math.cos(t)) ** 2)
            x, y = 501 + i * 60, 126 - 34 * lift
            half = 21 + 10 * lift
            card.rect(x-half, y-half, half*2, half*2, color, 12)
            card.text((">", "◇", "+", "○", "=", "⌁")[i], x, y+8, 25, "background", 700, anchor="middle")
    elif slug == "aether":
        for i in range(5):
            y = 39 + 32*i
            for side in (-1, 1):
                x = 650 + side*158
                card.line(x, y, 650, 103, "#546590")
                card.shape("circle", cx=x, cy=y, r=6, fill="blue")
                p = (phase*2 + i*.19) % 1
                if side == 1:
                    p = 1-p
                card.shape("circle", cx=x+(650-x)*p, cy=y+(103-y)*p, r=5, fill="mint")
        card.rect(616, 69, 68, 68, "raised", 17, "blue")
        for y in (88, 101, 114):
            card.rect(631, y, 38, 5, "mint", 2)
    elif slug == "taskboard":
        for i, label in enumerate(("Build", "Scan", "Deploy")):
            x = 512 + 138*i
            if i < 2:
                card.line(x, 87, x+138, 87, "muted")
            color = ("blue", "gold", "mint")[i]
            card.shape("circle", cx=x, cy=87, r=29, fill="background", stroke=color, stroke_width=2)
            card.shape("circle", cx=x, cy=87, r=9+11*max(0,math.cos(t-i*math.tau/3)), fill=color)
            card.text(label, x, 158, 20, "secondary", anchor="middle")
    else:
        for i in range(20):
            height = 25 + 93 * (.5 + .5*math.sin(i*.49-t)) * (.7+.3*math.sin(i*4))
            card.rect(477+i*18, 163-height, 11, height, "rose" if i%4 else "violet", 5)
    return card


def section_art(design, name, phase=0):
    systems = name == "systems"
    title = "Systems & backend" if systems else "Skills & tools"
    card = panel(design, title, "blue" if systems else "rose", 134)
    card.text(title, 36, 80, 36, weight=700)
    colors = ("mint", "blue", "violet", "rose", "gold")
    for i, color in enumerate(colors):
        x = 510 + 73 * i
        if systems:
            if i < 4:
                card.line(x, 67, x+73, 67, "muted")
                card.shape("circle", cx=x+73*phase, cy=67, r=4, fill=color)
            card.rect(x-18, 49, 36, 36, "raised", 10, color)
            card.shape("circle", cx=x, cy=67, r=6, fill=color)
        else:
            y = 67 + 13 * math.sin(math.tau * phase + i)
            card.rect(x-29, y-29, 58, 58, "raised", 16, color)
            card.text(("<>", "{}", "//", "#", ">_")[i], x, y+8, 24, color, 700, mono=True, anchor="middle")
    return card


CONTACTS = {"portfolio": ("Portfolio", "mint"), "linkedin": ("LinkedIn", "blue"), "email": ("Email", "rose")}


def contact(design, name, phase=0):
    label, color = CONTACTS[name]
    card = Card(design, label, 240, panel=False)
    fill = card.gradient("button", [("0%", "#191939", 1), ("100%", "#0c142a", 1)])
    card.rect(3, 3, 874, 234, fill, 48, color)
    t = math.tau * phase
    y = round(120 - 13 * math.sin(t))
    card.shape("circle", cx=128, cy=y, r=80 + 9*math.cos(t), fill=color, opacity=.13)
    if name == "portfolio":
        card.shape("circle", cx=128, cy=y, r=48, fill="none", stroke=color, stroke_width=7)
        card.shape("ellipse", cx=128, cy=y, rx=22+9*math.sin(t), ry=48, fill="none", stroke=color, stroke_width=6)
        card.shape("line", x1=80, x2=176, y1=y, y2=y, stroke=color, stroke_width=6)
    elif name == "linkedin":
        card.text("in", 128, y+33, 102, color, 700, anchor="middle")
    else:
        card.shape("rect", x=76, y=y-36, width=104, height=72, rx=10, fill="none", stroke=color, stroke_width=7)
        card.shape("path", d=f"M78 {y-31} L128 {y+6} L178 {y-31}", fill="none", stroke=color, stroke_width=7)
    card.text(label, 254, 151, 88, "ink", 700)
    shift = round(12 * math.sin(t))
    card.shape("path", d="M750 147 l56 -56 m-51 0 h51 v51", stroke=color, fill="none",
               transform=f"translate({shift} {-shift})", stroke_linecap="round", stroke_width=10)
    return card
