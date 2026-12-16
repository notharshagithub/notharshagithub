import textwrap
from xml.etree.ElementTree import Element, SubElement, tostring

FULL = {"title": 36, "body": 24, "label": 20}
TILE = {"title": 52, "body": 34, "label": 29}


def wrapped(value, width):
    return textwrap.wrap(value, width=width, break_long_words=False, break_on_hyphens=False)


class Card:
    def __init__(self, design, title, height, accent="violet", panel=True, compact=False):
        self.design = design
        self.accent = accent
        self.type = TILE if compact else FULL
        self.width = design["width"]
        self.height = height
        self.svg = Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg", "width": str(self.width),
            "height": str(height), "viewBox": f"0 0 {self.width} {height}",
            "role": "img", "aria-label": title,
        })
        SubElement(self.svg, "title").text = title
        self.defs = SubElement(self.svg, "defs")
        if panel:
            self.gradient("panel", [("0%", "surface", 1), ("100%", "background", 1)])
            self.rect(1, 1, self.width - 2, height - 2, "url(#panel)", 28, "border")
            self.rect(44, 1, 110, 3, accent, 1)

    def shape(self, tag, **attrs):
        clean = {key.replace("_", "-"): str(self.design.get(val, val) if isinstance(val, str) else val)
                 for key, val in attrs.items()}
        return SubElement(self.svg, tag, clean)

    def gradient(self, name, stops, radial=False):
        if radial:
            element = SubElement(self.defs, "radialGradient", {"id": name})
        else:
            element = SubElement(self.defs, "linearGradient", {
                "id": name, "x1": "0%", "x2": "100%", "y1": "0%", "y2": "100%",
            })
        for offset, color, opacity in stops:
            SubElement(element, "stop", {"offset": offset, "stop-color": self.design.get(color, color),
                                         "stop-opacity": str(opacity)})
        return f"url(#{name})"

    def rect(self, x, y, width, height, fill, radius=0, stroke=None):
        attrs = {"stroke": stroke} if stroke else {}
        self.shape("rect", x=x, y=y, width=width, height=height, rx=radius, fill=fill, **attrs)

    def line(self, x1, y1, x2, y2, color="border"):
        self.shape("line", x1=x1, x2=x2, y1=y1, y2=y2, stroke=color)

    def text(self, value, x, y, size=32, tone="ink", weight=400, mono=False, anchor="start"):
        font = "DejaVu Sans Mono, monospace" if mono else "DejaVu Sans, sans-serif"
        self.shape("text", x=x, y=y, font_family=font, font_size=size, fill=tone,
                   font_weight=weight, text_anchor=anchor).text = str(value)

    def tag(self, value, x=44, y=63, tone=None):
        self.text(value.upper(), x, y, self.type["label"], tone or self.accent, 400, mono=True)

    def paragraph(self, value, x, y, width=None, size=None, tone="secondary"):
        size = size or self.type["body"]
        for line in wrapped(value, width or 1430 // size):
            self.text(line, x, y, size, tone)
            y += size + 10
        return y

    def heading(self, tag, title):
        self.tag(tag)
        self.text(title, 44, 127, self.type["title"], weight=700)
        self.line(44, 155, 836, 155)

    def diagram(self, nodes, y, size=24):
        start = 44
        gap = 20
        width = (792 - gap * (len(nodes) - 1)) / len(nodes)
        for index, node in enumerate(nodes):
            x = start + index * (width + gap)
            self.rect(x, y, width, 64, "raised", 12, "border")
            self.text(node, x + width / 2, y + 32 + round(size * .32), size, "ink", 400, anchor="middle")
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
                   fill="none", stroke=self.accent, stroke_width=4, stroke_linejoin="round")
        self.shape("circle", cx=points[-1][0], cy=points[-1][1], r=5, fill="ink")

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(tostring(self.svg, encoding="unicode") + "\n")
