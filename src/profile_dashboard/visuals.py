import math

from .design import FULL, TILE, Card


def hero(design, profile, motion=0):
    card = Card(design, f'{profile["name"]} · {profile["role"]}', 490, panel=False)
    field = card.gradient("hero-field", [("0%", "#1a1846", 1), ("48%", "#0b142d", 1), ("100%", "#101b38", 1)])
    nebula = card.gradient("orbit-glow", [("0%", "#5145ea", .54), ("64%", "#3835a8", .20),
                                         ("100%", "#3835a8", 0)], radial=True)
    signal = card.gradient("hero-signal", [("0%", "rose", .5), ("40%", "violet", 1), ("100%", "mint", .9)])
    card.rect(1, 1, 878, 488, field, 30, "border")
    card.shape("ellipse", cx=652, cy=239, rx=215, ry=230, fill=nebula)
    for x in range(482, 846, 22):
        for y in range(54, 445, 22):
            card.shape("circle", cx=x, cy=y, r=1, fill="blue", opacity=.21)
    cx, cy = 665, 246
    for rx, ry in ((148, 148), (177, 79), (176, 98), (189, 128)):
        rotation = 0 if rx == ry else -29 if rx == 177 else 36 if rx == 176 else -7
        card.shape("ellipse", cx=cx, cy=cy, rx=rx, ry=ry, fill="none", stroke=signal,
                   stroke_width=1.4, opacity=.36, transform=f"rotate({rotation} {cx} {cy})")
    for ring in range(7):
        points = []
        for degree in range(0, 361, 6):
            angle = math.radians(degree)
            radius = 88 + ring * 9 + 12 * math.sin(3 * angle + ring * .33 + motion)
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            points.append(f"{x:.1f},{y:.1f}")
        card.shape("polyline", points=" ".join(points), fill="none", stroke=signal,
                   stroke_width=1.15, opacity=.17 + ring * .075)
    core = card.gradient("orbit-core", [("0%", "#6475e9", .65), ("46%", "#272858", .48),
                                        ("100%", "#152044", 0)], radial=True)
    card.shape("circle", cx=cx, cy=cy, r=87, fill=core)
    card.shape("path", d="M625 214 L603 246 L625 278 M705 214 L727 246 L705 278 M680 209 L649 283",
               fill="none", stroke="ink", stroke_width=5, stroke_linecap="round", stroke_linejoin="round")
    for index, (radius, angle, color) in enumerate(((148, 3.9, "violet"), (148, .22, "mint"),
                                                   (148, 1.96, "rose"))):
        angle += motion * (.7 + index * .15)
        x, y = round(cx + radius * math.cos(angle), 1), round(cy + radius * math.sin(angle), 1)
        card.shape("circle", cx=x, cy=y, r=12, fill=color, opacity=.17)
        card.shape("circle", cx=x, cy=y, r=4.8, fill=color)
    card.rect(44, 44, 49, 45, "#282854", 13, "#55518a")
    card.text("HS", 68.5, 75, 22, "ink", 700, mono=True, anchor="middle")
    card.tag("Software engineer", 109, 76, "mint")
    first, _, last = profile["name"].partition(" ")
    card.text(first, 44, 195, 74, "ink", 700)
    card.text(last, 44, 275, 74, signal, 700)
    card.text("Builder · Problem solver", 48, 342, 28, "secondary", 600)
    card.line(48, 411, 831, 411, "#3d4771")
    card.text("Systems   /   Web   /   AI", 48, 457, FULL["body"], "secondary")
    card.text("@" + profile["github"], 832, 457, FULL["label"], "muted", mono=True, anchor="end")
    return card


def dock(design, item, motion=0):
    card = Card(design, item["name"], 612, "mint")
    card.heading("Featured open source · Linux", item["name"])
    card.paragraph(item["summary"], 44, 201)
    wallpaper = card.gradient("dock-wallpaper", [("0%", "#161d4f", 1), ("57%", "#272566", 1),
                                                 ("100%", "#11444d", 1)])
    glass = card.gradient("dock-glass", [("0%", "#35477c", .96), ("100%", "#1d2b55", .95)])
    mint = card.gradient("dock-ribbon", [("0%", "violet", .45), ("60%", "mint", .75), ("100%", "blue", .2)])
    card.rect(44, 276, 792, 235, wallpaper, 21, "#545698")
    for i in range(7):
        y = 360 + i * 17
        card.shape("path", d=f"M45 {y} C237 {y-100} 380 {y+37} 544 {y-22} S755 {y-46} 835 {y-22}",
                   fill="none", stroke=mint, stroke_width=1.45, opacity=.38)
    card.rect(74, 302, 202, 100, "#111d42", 12, "#485888")
    card.rect(89, 318, 72, 5, "mint", 2)
    for index, length in enumerate((116, 148, 98)):
        card.rect(90, 340 + 14 * index, length, 4, "#6585bb", 2)
    card.rect(223, 413, 483, 72, glass, 24, "#788dd2")
    colors = ("blue", "mint", "violet", "rose", "gold", "blue", "mint")
    for index, color in enumerate(colors):
        x = 272 + index * 63
        hover = max(0.0, 1 - abs(index - motion))
        size = 45 + 17 * hover
        y = 449 - 9 * hover
        card.rect(x - size / 2, y - size / 2, size, size, color, 12)
        if index % 3 == 0:
            card.shape("circle", cx=x, cy=y, r=8, fill="none", stroke="#152344", stroke_width=3)
        elif index % 3 == 1:
            card.shape("path", d=f"M{x-8} {y+5} L{x} {y-7} L{x+8} {y+5}",
                       fill="none", stroke="#152344", stroke_width=3, stroke_linejoin="round")
        else:
            card.rect(x - 8, y - 7, 16, 14, "#152344", 4)
    card.tag("Python / GTK / Cairo / Wayland", 44, 568, "mint")
    return card


def project_flow(card, labels, y):
    card.diagram(labels, y, size=TILE["label"])
    for index in range(len(labels) - 1):
        x = 44 + (index + 1) * (792 + 20) / len(labels) - 10
        card.shape("circle", cx=x, cy=y + 32, r=3.4, fill=card.accent)


def lan_traffic(card, y, phase):
    """Show the HTTP exchange and events travelling in opposite directions."""
    card.rect(44, y, 792, 106, "background", 16, "border")
    lanes = (("HTTP request", 30, "blue", 1), ("SSE events", 76, "mint", -1))
    for label, offset, color, direction in lanes:
        line_y = y + offset
        card.text(label, 64, line_y + 9, TILE["label"], color, 600)
        start, end = (309, 798) if direction == 1 else (798, 309)
        card.line(305, line_y, 800, line_y, "border")
        for tick in range(320, 800, 37):
            card.shape("circle", cx=tick, cy=line_y, r=2, fill="muted", opacity=.28)
        card.shape("path",
                   d=f"M{end - 6 * direction} {line_y - 6} L{end} {line_y} L{end - 6 * direction} {line_y + 6}",
                   fill="none", stroke=color, stroke_width=2, stroke_linecap="round")
        progress = max(0, min(1, phase * 2 - (direction == -1)))
        head = start + (end - start) * progress
        if 0 < progress < 1:
            tail = head - direction * min(100, abs(head - start))
            card.shape("line", x1=tail, x2=head, y1=line_y, y2=line_y,
                       stroke=color, opacity=.7, stroke_width=3, stroke_linecap="round")
            card.shape("circle", cx=head, cy=line_y, r=11, fill=color, opacity=.24)
            card.shape("circle", cx=head, cy=line_y, r=5.5, fill=color)
        elif progress == 1:
            card.shape("line", x1=start, x2=end, y1=line_y, y2=line_y,
                       stroke=color, opacity=.4, stroke_width=2)


def deployment_path(card, y, phase):
    """Light each delivery stage as the illustrated pipeline advances."""
    card.rect(44, y, 792, 106, "background", 16, "border")
    for i, (label, color) in enumerate((("Build image", "blue"), ("Scan image", "gold"), ("Deploy", "mint"))):
        x = 62 + i * 257
        progress = max(0, min(1, phase * 3 - i))
        card.text(label, x, y + 40, TILE["label"], color if progress else "secondary", 600)
        card.rect(x, y + 62, 226, 8, "raised", 4)
        if progress:
            card.rect(x, y + 62, round(226 * progress, 1), 8, color, 4)
        if progress == 1:
            card.shape("circle", cx=x + 210, cy=y + 30, r=13, fill=color, opacity=.22)
            card.shape("path", d=f"M{x+204} {y+30} l4 4 l8 -8", stroke=color, fill="none",
                       stroke_width=2.4, stroke_linecap="round", stroke_linejoin="round")
