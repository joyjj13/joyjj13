import colorsys, html, os, re, urllib.request

def shift(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if 180 <= h * 360 <= 250 and s > 0.08:  # blue lang ang papalitan
        r, g, b = (round(v * 255) for v in colorsys.hls_to_rgb(265 / 360, l, s))
    return r, g, b

def hex_color(m):
    x = m.group(1)
    if len(x) in (3, 4):
        x = "".join(c * 2 for c in x)
    rgb = shift(*(int(x[i:i + 2], 16) for i in (0, 2, 4)))
    return "#%02x%02x%02x" % rgb + x[6:]

def rgb_color(m):
    return m.group(1) + "%d,%d,%d" % shift(*map(int, m.group(2, 3, 4)))

def recolor(svg):
    svg = re.sub(r"(?<![&\w])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])", hex_color, svg)
    return re.sub(r"(rgba?\(\s*)(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", rgb_color, svg)

def main():
    os.makedirs("assets", exist_ok=True)
    count = 0

    def card(m):
        nonlocal count
        block = m.group(0)
        url = html.unescape(re.search(r'<img src="([^"]+)"', block).group(1))
        url = url.replace("mode=light", "mode=dark")
        req = urllib.request.Request(url, headers={"User-Agent": "profile-readme"})
        svg = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
        if "<svg" not in svg:
            raise SystemExit("Hindi SVG ang sagot: " + url)
        path = "assets/card-%02d.svg" % count
        count += 1
        with open(path, "w", encoding="utf-8") as f:
            f.write(recolor(svg))
        attrs = re.search(r'<img src="[^"]+"([^>]*)>', block).group(1)
        return '<img src="%s"%s>' % (path, attrs)

    with open("template.md", encoding="utf-8") as f:
        text = f.read()
    result = re.sub(r"<picture>.*?</picture>", card, text, flags=re.S)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(result)
    print("Cards:", count)

if __name__ == "__main__":
    main()
