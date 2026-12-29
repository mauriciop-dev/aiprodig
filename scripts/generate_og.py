#!/usr/bin/env python3
"""Genera imagenes Open Graph (1200x630) coherentes con la marca ProDig."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "og")

WIDTH = 1200
HEIGHT = 630


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Carga fuente Segoe UI / Arial en Windows o fallback por defecto."""
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    return tuple(int(hx[i : i + 2], 16) for i in (0, 2, 4))


def draw_gradient_bg(img: Image.Image, c1: str, c2: str, c3: str) -> None:
    """Fondo degradado diagonal estilo hero ProDig (#1a1a2e -> #16213e -> #0f3460)."""
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    r3, g3, b3 = hex_to_rgb(c3)
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        t = y / HEIGHT
        if t < 0.5:
            k = t * 2
            r = int(r1 + (r2 - r1) * k)
            g = int(g1 + (g2 - g1) * k)
            b = int(b1 + (b2 - b1) * k)
        else:
            k = (t - 0.5) * 2
            r = int(r2 + (r3 - r2) * k)
            g = int(g2 + (g3 - g2) * k)
            b = int(b2 + (b3 - b2) * k)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))


def draw_top_bar(draw: ImageDraw.ImageDraw) -> None:
    """Barra superior con los 4 colores de acento del header de ProDig."""
    colors = ["#4285f4", "#0f9d58", "#fbbc04", "#ea4335"]
    seg = WIDTH // len(colors)
    for i, col in enumerate(colors):
        x0 = i * seg
        x1 = WIDTH if i == len(colors) - 1 else (i + 1) * seg
        draw.rectangle([x0, 0, x1, 10], fill=hex_to_rgb(col))


def draw_network_accents(img: Image.Image, accent_hex: str) -> None:
    """Nodos geometricos sutiles en el lateral derecho evocando el canvas Three.js."""
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    ar, ag, ab = hex_to_rgb(accent_hex)

    nodes = [
        (950, 150, 42),
        (1090, 230, 26),
        (890, 320, 32),
        (1040, 410, 48),
        (920, 500, 22),
        (1120, 520, 30),
    ]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (3, 4), (3, 5), (1, 5)]
    for i, j in edges:
        x0, y0, _ = nodes[i]
        x1, y1, _ = nodes[j]
        odraw.line([(x0, y0), (x1, y1)], fill=(ar, ag, ab, 70), width=2)

    for x, y, rad in nodes:
        odraw.ellipse(
            [x - rad, y - rad, x + rad, y + rad],
            fill=(ar, ag, ab, 35),
            outline=(ar, ag, ab, 140),
            width=2,
        )

    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), cand, font=font)
        if bbox[2] - bbox[0] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def generate_card(
    filename: str,
    badge: str,
    title: str,
    subtitle: str,
    accent: str,
    tags: list[str],
) -> None:
    img = Image.new("RGB", (WIDTH, HEIGHT), (26, 26, 46))
    draw_gradient_bg(img, "#1a1a2e", "#16213e", "#0f3460")
    draw_network_accents(img, accent)
    draw = ImageDraw.Draw(img)
    draw_top_bar(draw)

    font_logo = load_font(34, bold=True)
    font_badge = load_font(22, bold=True)
    font_title = load_font(54, bold=True)
    font_sub = load_font(28, bold=False)
    font_tag = load_font(20, bold=True)
    font_footer = load_font(22, bold=False)

    # Logo ProDig
    draw.text((72, 54), "ProDig", font=font_logo, fill=(255, 255, 255))
    draw.text((198, 63), "Prospectiva Digital", font=load_font(22, bold=False), fill=(148, 163, 184))

    # Badge categoria
    badge_bbox = draw.textbbox((0, 0), badge, font=font_badge)
    bw = (badge_bbox[2] - badge_bbox[0]) + 36
    bh = 42
    draw.rounded_rectangle([72, 130, 72 + bw, 130 + bh], radius=21, fill=hex_to_rgb(accent))
    draw.text((90, 137), badge, font=font_badge, fill=(255, 255, 255))

    # Titulo principal
    y_cursor = 198
    for line in wrap_text(draw, title, font_title, 780):
        draw.text((72, y_cursor), line, font=font_title, fill=(255, 255, 255))
        y_cursor += 66

    # Subtitulo
    y_cursor += 14
    for line in wrap_text(draw, subtitle, font_sub, 760):
        draw.text((72, y_cursor), line, font=font_sub, fill=(203, 213, 225))
        y_cursor += 38

    # Pills tecnologicos
    tx = 72
    ty = 472
    for tag in tags:
        tb = draw.textbbox((0, 0), tag, font=font_tag)
        tw = (tb[2] - tb[0]) + 30
        draw.rounded_rectangle(
            [tx, ty, tx + tw, ty + 38],
            radius=19,
            fill=(30, 41, 59),
            outline=hex_to_rgb(accent),
            width=2,
        )
        draw.text((tx + 15, ty + 7), tag, font=font_tag, fill=(226, 232, 240))
        tx += tw + 14

    # Footer
    draw.line([(72, 548), (WIDTH - 72, 548)], fill=(51, 65, 85), width=2)
    draw.text((72, 566), "aiprodig.com  |  Bogotá, Colombia  |  WhatsApp +57 314 489 7092", font=font_footer, fill=(148, 163, 184))

    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, filename)
    img.save(out_path, format="PNG", optimize=True)
    print(f"Generada: {out_path} ({WIDTH}x{HEIGHT})")


def main() -> None:
    cards = [
        (
            "agentes-ia-operacion.png",
            "AGENTES DE IA • OPERACIÓN",
            "Agentes de IA para Ventas, Soporte y Operación",
            "Orquestación autónoma conectada a tus APIs, n8n y CRM para cotizar y resolver 24/7.",
            "#4285f4",
            ["APIs & Webhooks", "n8n + Google ADK", "CRM en tiempo real"],
        ),
        (
            "whatsapp-business-api.png",
            "WHATSAPP BUSINESS API • COLOMBIA",
            "WhatsApp Business API Oficial para Empresas",
            "Enrutamiento inteligente a asesores, trazabilidad completa y cumplimiento Meta.",
            "#0f9d58",
            ["API Oficial Meta", "Multi-agente", "Trazabilidad & CRM"],
        ),
        (
            "marketing-automation-crm.png",
            "MARKETING AUTOMATION & CRM",
            "Automatización de Marketing y Pipeline CRM",
            "Captación, calificación automática de leads y sincronización comercial para pymes.",
            "#667eea",
            ["Lead Scoring IA", "Pipeline CRM", "Seguimiento 24/7"],
        ),
    ]
    for card in cards:
        generate_card(*card)


if __name__ == "__main__":
    main()
