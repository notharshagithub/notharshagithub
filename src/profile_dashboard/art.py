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

    # The still frame shows the completed merge. Motion traces the same path.
    t = 1 if phase is None else phase
    for x in range(467, 852, 19):
        for y in range(44, 239, 19):
            card.shape("circle", cx=x, cy=y, r=1, fill="blue", opacity=.25)
    card.text("main", 475, 82, 21, "mint", mono=True)
    card.text("feature", 611, 162, 20, "violet", mono=True)
    card.shape("path", d="M478 108 H835", stroke="mint", stroke_width=4, fill="none")
    route = "M540 108 C580 108 560 191 605 191 H710 C755 191 735 108 775 108"
    card.shape("path", d=route, stroke="#464372", fill="none", stroke_width=4)
    # Sample the two bends so the glow follows the branch at a steady speed.
    points = []
    for i in range(101):
        u = i / 100
        x = 540 + 65 * (3*u*(1-u)**2*.615 + 3*u*u*(1-u)*.308 + u**3)
        points.append((x, 108 + 83*u*u*(3-2*u)))
    middle = [(605+i, 191) for i in range(1,106)]
    points += middle + [(1315-x, y) for x, y in reversed(points)]
    progress = min(t/.28, 1) * 100 + min(max((t-.28)/.25, 0), 1) * 105
    progress += min(max((t-.68)/.2, 0), 1) * 101
    trace = points[:int(progress)+1]
    if len(trace) > 1:
        card.shape("polyline", points=" ".join(f"{x:.1f},{y:.1f}" for x,y in trace),
                   fill="none", stroke="violet", stroke_width=5, stroke_linecap="round")
    for x, y, at, color in ((478,108,0,"mint"), (540,108,0,"mint"), (657,108,0,"mint"),
                            (605,191,.28,"violet"), (710,191,.53,"rose"), (775,108,.88,"mint")):
        if t >= at:
            card.shape("circle", cx=x, cy=y, r=10, fill="background", stroke=color, stroke_width=4)
            card.shape("circle", cx=x, cy=y, r=4, fill=color)
    x, y = trace[-1]
    color = "mint" if t >= .88 else "violet"
    for radius, opacity in ((25,.12), (16,.28), (7,1)):
        card.shape("circle", cx=x, cy=y, r=radius, fill=color, opacity=opacity)
    status = "Create branch"
    for threshold, message in ((.28, "Commit changes"), (.53, "Run tests"), (.63, "Tests passed"),
                               (.72, "Merge feature"), (.88, "Merged into main")):
        if t >= threshold:
            status = message
    card.text("›", 494, 270, 32, "mint", 700)
    card.text(status, 529, 269, 22, "ink", mono=True)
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
