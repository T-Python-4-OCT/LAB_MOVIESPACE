import colorsys

from PIL import Image

FALLBACK = "#a78bfa"


def poster_color(file) -> str:
    try:
        file.open("rb")
        file.seek(0)
        image = Image.open(file).convert("RGB")
        image.thumbnail((96, 96))
        file.seek(0)
    except (OSError, ValueError):
        return FALLBACK

    quantized = image.quantize(colors=10, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette()
    total = image.width * image.height

    best_score, best = 0.0, None
    for count, index in quantized.getcolors():
        r, g, b = (value / 255 for value in palette[index * 3:index * 3 + 3])
        hue, light, sat = colorsys.rgb_to_hls(r, g, b)
        chroma = max(r, g, b) - min(r, g, b)
        visible = min(1.0, max(0.0, (light - 0.06) / 0.2)) * min(1.0, max(0.0, (0.97 - light) / 0.2))
        score = (count / total) ** 0.6 * chroma ** 1.2 * visible
        if score > best_score:
            best_score, best = score, (hue, light, sat)

    if best is None or best_score < 0.004:
        return FALLBACK

    hue, light, sat = best
    sat = min(max(sat, 0.6), 0.92)
    light = min(max(light, 0.6), 0.68)
    r, g, b = colorsys.hls_to_rgb(hue, light, sat)
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))
