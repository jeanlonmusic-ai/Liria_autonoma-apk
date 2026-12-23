import os
import re
import math
import random
import shutil
import textwrap
from PIL import Image, ImageDraw, ImageFont

CARPETA_MANGAS = os.path.expanduser("~/mangas_creados_por_liria")
CARPETA_DESCARGAS = os.path.expanduser("~/storage/downloads/Mangas_Liria")
os.makedirs(CARPETA_MANGAS, exist_ok=True)
os.makedirs(CARPETA_DESCARGAS, exist_ok=True)

PALETAS = {
    "cyberpunk": {"fondo": (18, 16, 36), "acento": (0, 240, 255), "secundario": (255, 0, 128), "texto": (245, 245, 255)},
    "accion_shonen": {"fondo": (25, 20, 20), "acento": (255, 195, 0), "secundario": (230, 57, 70), "texto": (255, 255, 255)},
    "fantasia_oscura": {"fondo": (20, 24, 32), "acento": (157, 78, 221), "secundario": (67, 170, 139), "texto": (240, 240, 245)},
    "manga_clasico_color": {"fondo": (245, 242, 235), "acento": (220, 47, 2), "secundario": (30, 30, 35), "texto": (20, 20, 25)}
}

def cargar_fuente(tamano):
    rutas = [
        "/system/fonts/Roboto-Bold.ttf",
        "/system/fonts/DroidSans-Bold.ttf",
        "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
    ]
    for r in rutas:
        if os.path.exists(r):
            return ImageFont.truetype(r, tamano)
    return ImageFont.load_default()

def dibujar_degradado(draw, x1, y1, x2, y2, color1, color2):
    alto = max(1, y2 - y1)
    for i in range(alto):
        ratio = i / alto
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        draw.line([(x1, y1 + i), (x2, y1 + i)], fill=(r, g, b))

def dibujar_trama_puntos(draw, x1, y1, x2, y2, color, paso=18, radio=2):
    for y in range(y1 + 6, y2 - 6, paso):
        desplazamiento = (paso // 2) if ((y // paso) % 2 == 0) else 0
        for x in range(x1 + 6 + desplazamiento, x2 - 6, paso):
            draw.ellipse([x - radio, y - radio, x + radio, y + radio], fill=color)

def dibujar_lineas_velocidad(draw, cx, cy, x1, y1, x2, y2, color, cantidad=65):
    radio_max = math.hypot(x2 - x1, y2 - y1)
    for _ in range(cantidad):
        angulo = random.uniform(0, 2 * math.pi)
        r_inicio = random.uniform(radio_max * 0.22, radio_max * 0.45)
        r_fin = radio_max * 0.95
        px1 = cx + math.cos(angulo) * r_inicio
        py1 = cy + math.sin(angulo) * r_inicio
        px2 = cx + math.cos(angulo) * r_fin
        py2 = cy + math.sin(angulo) * r_fin
        grosor = random.choice([1, 2, 3])
        draw.line([(px1, py1), (px2, py2)], fill=color, width=grosor)

def dibujar_destello_impacto(draw, cx, cy, radio, color_ext, color_int):
    puntos = []
    puntas = 16
    for i in range(puntas * 2):
        ang = (i * math.pi) / puntas
        r = radio if i % 2 == 0 else radio * 0.42
        puntos.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(puntos, fill=color_ext)
    puntos_int = []
    for i in range(puntas * 2):
        ang = (i * math.pi) / puntas
        r = (radio * 0.65) if i % 2 == 0 else (radio * 0.25)
        puntos_int.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(puntos_int, fill=color_int)

def dibujar_personaje_estilizado(draw, cx, cy, escala, color_base, color_aura, es_gato=True):
    for r in range(int(75 * escala), int(35 * escala), -8):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color_aura, width=2)
    capa = [
        (cx - 45 * escala, cy + 70 * escala),
        (cx - 25 * escala, cy - 10 * escala),
        (cx + 25 * escala, cy - 10 * escala),
        (cx + 55 * escala, cy + 70 * escala)
    ]
    draw.polygon(capa, fill=color_base, outline=color_aura)
    r_cab = 32 * escala
    draw.ellipse([cx - r_cab, cy - 55 * escala, cx + r_cab, cy + 10 * escala], fill=(25, 25, 35), outline=color_aura, width=3)
    if es_gato:
        draw.polygon([(cx - 28 * escala, cy - 42 * escala), (cx - 18 * escala, cy - 78 * escala), (cx - 5 * escala, cy - 52 * escala)], fill=color_base, outline=color_aura)
        draw.polygon([(cx + 28 * escala, cy - 42 * escala), (cx + 18 * escala, cy - 78 * escala), (cx + 5 * escala, cy - 52 * escala)], fill=color_base, outline=color_aura)
    else:
        draw.ellipse([cx - 38 * escala, cy - 68 * escala, cx - 12 * escala, cy - 42 * escala], fill=color_base, outline=color_aura, width=2)
        draw.ellipse([cx + 12 * escala, cy - 68 * escala, cx + 38 * escala, cy - 42 * escala], fill=color_base, outline=color_aura, width=2)
    draw.polygon([(cx - 20 * escala, cy - 26 * escala), (cx - 6 * escala, cy - 20 * escala), (cx - 18 * escala, cy - 16 * escala)], fill=color_aura)
    draw.polygon([(cx + 20 * escala, cy - 26 * escala), (cx + 6 * escala, cy - 20 * escala), (cx + 18 * escala, cy - 16 * escala)], fill=color_aura)

def dibujar_globo_dialogo(draw, x, y, ancho, texto, fuente, tipo="normal"):
    lineas = textwrap.wrap(texto, width=max(15, int(ancho // 11)))
    alto_linea = 24
    alto = len(lineas) * alto_linea + 26
    x2, y2 = x + ancho, y + alto

    if tipo == "grito":
        draw.rectangle([x - 4, y - 4, x2 + 4, y2 + 4], fill=(255, 230, 0), outline=(15, 15, 20), width=4)
        draw.rectangle([x, y, x2, y2], fill=(255, 255, 255), outline=(15, 15, 20), width=3)
    else:
        draw.rounded_rectangle([x + 5, y + 5, x2 + 5, y2 + 5], radius=18, fill=(10, 10, 15))
        draw.rounded_rectangle([x, y, x2, y2], radius=18, fill=(255, 255, 255), outline=(15, 15, 20), width=3)
        draw.polygon([(x + 30, y2), (x + 20, y2 + 18), (x + 50, y2)], fill=(255, 255, 255), outline=(15, 15, 20))

    y_texto = y + 13
    for linea in lineas:
        draw.text((x + 16, y_texto), linea, fill=(15, 15, 20), font=fuente)
        y_texto += alto_linea

def generar_pagina_manga(titulo, escenas, estilo="accion_shonen", num_pagina=1):
    slug = re.sub(r'[^a-z0-9]+', '_', titulo.lower()).strip('_')[:30]
    dir_obra = os.path.join(CARPETA_MANGAS, slug)
    os.makedirs(dir_obra, exist_ok=True)

    paleta = PALETAS.get(estilo, PALETAS["accion_shonen"])
    ANCHO, ALTO = 1080, 1620
    img = Image.new("RGB", (ANCHO, ALTO), (12, 12, 16))
    draw = ImageDraw.Draw(img)

    f_titulo = cargar_fuente(36)
    f_dialogo = cargar_fuente(20)
    f_sfx = cargar_fuente(42)

    draw.rectangle([30, 25, ANCHO - 30, 95], fill=paleta["secundario"], outline=(255, 255, 255), width=3)
    draw.text((50, 42), f"{titulo.upper()}  |  PÁG. {num_pagina}", fill=(255, 255, 255), font=f_titulo)

    vinetas = [
        (30, 115, ANCHO - 30, 470),
        (30, 490, 520, 980),
        (540, 490, ANCHO - 30, 980),
        (30, 1000, ANCHO - 30, ALTO - 35)
    ]

    for idx, box in enumerate(vinetas):
        x1, y1, x2, y2 = box
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        escena = escenas[idx] if idx < len(escenas) else {"texto": "¡El combate continúa!", "sfx": "¡ZAS!", "tipo": "normal"}

        c_top = paleta["fondo"]
        c_bot = paleta["secundario"] if idx in [0, 3] else (35, 40, 65)
        dibujar_degradado(draw, x1, y1, x2, y2, c_top, c_bot)
        dibujar_trama_puntos(draw, x1, y1, x2, y2, paleta["acento"], paso=18, radio=2)

        if idx in [1, 2, 3]:
            dibujar_lineas_velocidad(draw, cx, cy, x1, y1, x2, y2, (255, 255, 255), cantidad=75)
        if idx == 3:
            dibujar_destello_impacto(draw, cx, cy, 220, paleta["acento"], (255, 255, 255))

        if idx == 0:
            dibujar_personaje_estilizado(draw, x1 + 240, cy + 30, 1.1, paleta["secundario"], paleta["acento"], es_gato=True)
            dibujar_personaje_estilizado(draw, x2 - 240, cy + 30, 1.1, (40, 120, 220), (0, 255, 200), es_gato=False)
        elif idx == 1:
            dibujar_personaje_estilizado(draw, cx, cy + 40, 1.3, paleta["secundario"], paleta["acento"], es_gato=True)
        elif idx == 2:
            dibujar_personaje_estilizado(draw, cx, cy + 40, 1.3, (40, 120, 220), (0, 255, 200), es_gato=False)
        else:
            dibujar_personaje_estilizado(draw, cx - 130, cy + 50, 1.4, paleta["secundario"], paleta["acento"], es_gato=True)
            dibujar_personaje_estilizado(draw, cx + 130, cy + 50, 1.4, (40, 120, 220), (0, 255, 200), es_gato=False)

        sfx = escena.get("sfx", "")
        if sfx:
            sx, sy = x2 - 230, y1 + 25
            draw.text((sx + 4, sy + 4), sfx, fill=(0, 0, 0), font=f_sfx)
            draw.text((sx, sy), sfx, fill=paleta["acento"], font=f_sfx)

        draw.rectangle([x1, y1, x2, y2], outline=(255, 255, 255), width=6)

        dibujar_globo_dialogo(
            draw,
            x1 + 25,
            y1 + 20,
            min(420, (x2 - x1) - 50),
            escena["texto"],
            f_dialogo,
            tipo=escena.get("tipo", "normal")
        )

    ruta_png = os.path.join(dir_obra, f"pagina_{num_pagina}.png")
    img.save(ruta_png, quality=95)

    dir_descarga_obra = os.path.join(CARPETA_DESCARGAS, slug)
    os.makedirs(dir_descarga_obra, exist_ok=True)
    shutil.copy2(ruta_png, os.path.join(dir_descarga_obra, f"pagina_{num_pagina}.png"))
    return ruta_png

if __name__ == "__main__":
    escenas_demo = [
        {"texto": "¡Esta ciudad no es lo bastante grande para ambos, sombra felina!", "sfx": "¡GOOO!", "tipo": "normal"},
        {"texto": "¡Mis garras de relámpago cortarán tu destino en un instante!", "sfx": "¡KRAAAK!", "tipo": "grito"},
        {"texto": "¡No subestimes el ingenio del clan subterráneo!", "sfx": "¡FWOOSH!", "tipo": "normal"},
        {"texto": "¡CHOQUE DEFINITIVO: COLMILLO SOLAR VS. FILO DE SOMBRA!", "sfx": "¡BOOOOM!", "tipo": "grito"}
    ]
    ruta = generar_pagina_manga("El Duelo Eterno Entre Un Gato y Un Raton", escenas_demo, estilo="accion_shonen", num_pagina=1)
    print(f"Listo en Descargas: {ruta}")


# --- Puente de compatibilidad para auto-reparación de Liria ---
def crear_manga_o_comic(prompt_o_titulo="Manga de Liria", escenas=None, estilo="accion_shonen", num_pagina=1, **kwargs):
    if escenas is None:
        # Si Liria pasa solo una orden o descripción de texto, arma 3 escenas automáticas
        escenas = [
            {"texto": f"Inicio: {prompt_o_titulo}", "sfx": "¡GOOO!", "tipo": "normal"},
            {"texto": "El protagonista desata su poder en combate.", "sfx": "¡KRAAAK!", "tipo": "grito"},
            {"texto": "¡Impacto final y resolución de la escena!", "sfx": "¡BOOOOM!", "tipo": "grito"}
        ]
    return generar_pagina_o_comic_wrapper(prompt_o_titulo, escenas, estilo, num_pagina)

def generar_pagina_o_comic_wrapper(titulo, escenas, estilo, num_pagina):
    return generar_pagina_manga(titulo=titulo, escenas=escenas, estilo=estilo, num_pagina=num_pagina)
