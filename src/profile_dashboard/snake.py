"""A small, fixed-palette GIF encoder for offline contribution animation."""
from struct import pack

COLORS = ("080e20", "1e2b4d", "3d467f", "625cd3", "a69aff", "5be8d0")
WIDTH, HEIGHT = 220, 36


def blocks(data):
    return b"".join(bytes([len(data[i:i + 255])]) + data[i:i + 255]
                    for i in range(0, len(data), 255)) + b"\0"


def image_data(pixels):
    # Clear the dictionary before a code width change so all codes stay four bits.
    codes = []
    for index in range(0, len(pixels), 5):
        codes.append(8)
        codes.extend(pixels[index:index + 5])
    codes.append(9)
    if len(codes) % 2:
        codes.append(0)
    return b"\x03" + blocks(bytes(a | (b << 4) for a, b in zip(codes[::2], codes[1::2])))


def animation(path, weeks):
    weeks = weeks[-53:]
    if not weeks:
        return
    palette = bytes.fromhex("".join(COLORS + ("b1ffec", "f4f7ff")))
    data = bytearray(b"GIF89a" + pack("<HHBBB", WIDTH, HEIGHT, 0xF2, 0, 0) + palette)
    data.extend(bytes.fromhex("21ff0b") + b"NETSCAPE2.0" + bytes.fromhex("0301000000"))
    for frame in range(len(weeks) + 4):
        pixels = bytearray(WIDTH * HEIGHT)
        for col, week in enumerate(weeks):
            for day in week["contributionDays"]:
                row = day["weekday"]
                step = col * 7 + (row if col % 2 == 0 else 6 - row)
                head = frame * 7
                count = day["contributionCount"]
                shade = min(4, count.bit_length()) + 1 if count else 1
                if head - 9 <= step <= head:
                    shade = 6
                elif step < head:
                    shade = 1
                x, y = 4 + col * 4, 4 + row * 4
                for line in range(3):
                    start = (y + line) * WIDTH + x
                    pixels[start:start + 3] = bytes([shade]) * 3
        delay = 100 if frame in (0, len(weeks) + 3) else 9
        data.extend(b"!\xf9\x04\x04" + pack("<H", delay) + b"\0\0")
        data.extend(b"," + pack("<HHHHB", 0, 0, WIDTH, HEIGHT, 0))
        data.extend(image_data(pixels))
    path.write_bytes(data + b";")
