import textwrap
from xml.etree.ElementTree import Element, SubElement, tostring


class Card:
    def __init__(self, design, title, height):
        self.design = design
        self.width = design["width"]
        self.height = height
        self.svg = Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg", "width": str(self.width),
            "height": str(height), "viewBox": f"0 0 {self.width} {height}",
            "role": "img", "aria-label": title,
        })
        SubElement(self.svg, "title").text = title
        self.rect(1, 1, self.width - 2, height - 2, "background", 24, "border")

    def shape(self, tag, **attrs):
        clean = {key.replace("_", "-"): str(self.design.get(val, val) if isinstance(val, str) else val)
                 for key, val in attrs.items()}
        return SubElement(self.svg, tag, clean)

    def rect(self, x, y, width, height, fill, radius=0, stroke=None):
        attrs = {"stroke": stroke} if stroke else {}
        self.shape("rect", x=x, y=y, width=width, height=height, rx=radius, fill=fill, **attrs)

    def line(self, x1, y1, x2, y2, color="border"):
        self.shape("line", x1=x1, x2=x2, y1=y1, y2=y2, stroke=color)

    def text(self, value, x, y, size=32, tone="ink", weight=400, mono=False, anchor="start"):
        font = "DejaVu Sans Mono, monospace" if mono else "DejaVu Sans, sans-serif"
        self.shape("text", x=x, y=y, font_family=font, font_size=size, fill=tone,
                   font_weight=weight, text_anchor=anchor).text = str(value)

    def tag(self, value, x=44, y=63, tone="muted"):
        self.text(value.upper(), x, y, 26, tone, 400, mono=True)

    def paragraph(self, value, x, y, width=48, size=30, tone="secondary"):
        for line in textwrap.wrap(value, width=width, break_long_words=False, break_on_hyphens=False):
            self.text(line, x, y, size, tone)
            y += size + 10
        return y

    def heading(self, tag, title):
        self.tag(tag)
        self.text(title, 44, 127, 49, weight=700)
        self.line(44, 155, 836, 155)

    def diagram(self, nodes, y, size=24):
        start = 44
        gap = 20
        width = (792 - gap * (len(nodes) - 1)) / len(nodes)
        for index, node in enumerate(nodes):
            x = start + index * (width + gap)
            self.rect(x, y, width, 64, "raised", 12, "border")
            self.text(node, x + width / 2, y + 41, size, "ink", 400, anchor="middle")
            if index:
                self.line(x - gap, y + 32, x, y + 32, "muted")

    def sparkline(self, values, x, y, width, height):
        if len(values) < 2:
            return
        low, high = min(values), max(values)
        points = [(round(x + i * width / (len(values) - 1), 2),
                   round(y + height - ((value - low) / (high - low) if high != low else .5) * height, 2))
                  for i, value in enumerate(values)]
        self.shape("polyline", points=" ".join(f"{px},{py}" for px, py in points),
                   fill="none", stroke="ink", stroke_width=3, stroke_linejoin="round")
        self.shape("circle", cx=points[-1][0], cy=points[-1][1], r=5, fill="ink")

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(tostring(self.svg, encoding="unicode") + "\n")
