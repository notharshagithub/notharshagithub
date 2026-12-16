from .design import TILE, Card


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
