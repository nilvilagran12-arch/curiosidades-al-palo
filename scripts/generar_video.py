import subprocess
import math
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
FPS = 24
DURATION = 45
FRAMES = FPS * DURATION

OUT = Path("output")
OUT.mkdir(exist_ok=True)

def cargar_fuente(size):
    rutas = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for ruta in rutas:
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, size)
    return ImageFont.load_default()

titulo_font = cargar_fuente(48)
texto_font = cargar_fuente(32)

def leer_guion():
    archivos = sorted(OUT.glob("guion-*.md"))
    if not archivos:
        raise FileNotFoundError("No hay guiones en output/")

    texto = archivos[-1].read_text(encoding="utf-8")
    lineas = texto.splitlines()

    inicio_escenas = None

    for i, linea in enumerate(lineas):
        if "ESCENAS" in linea.upper() and ":" in linea:
            inicio_escenas = i + 1
            break

    if inicio_escenas is None:
        raise ValueError("No se encuentra la sección ESCENAS")

    escenas = []

    for linea in lineas[inicio_escenas:]:
        limpia = linea.strip()

        if limpia.upper().startswith("**DESCRIPCION") or limpia.upper().startswith("**DESCRIPCIÓN"):
            break

        if "ESCENA " in limpia.upper():
            escenas.append(limpia)

    if not escenas:
        raise ValueError("No se encontraron escenas")

    return escenas[:6]


def dibujar_personaje(draw, x, y, t):
    balanceo = math.sin(t * 3) * 12
    cabeza_y = y - 120 + math.sin(t * 4) * 5

    draw.ellipse(
        (x-32, cabeza_y-32, x+32, cabeza_y+32),
        outline="white", width=7
    )

    draw.line(
        (x, cabeza_y+32, x, y),
        fill="white", width=8
    )

    draw.line(
        (x, cabeza_y+55, x-55, y-35+balanceo),
        fill="white", width=7
    )
    draw.line(
        (x, cabeza_y+55, x+55, y-35-balanceo),
        fill="white", width=7
    )

    draw.line(
        (x, y, x-40, y+75+balanceo),
        fill="white", width=8
    )
    draw.line(
        (x, y, x+40, y+75-balanceo),
        fill="white", width=8
    )

def crear_frame(numero, escenas, duracion_escena):
    t = numero / FPS
    indice = min(int(t / duracion_escena), len(escenas)-1)
    escena = escenas[indice]

    imagen = Image.new("RGB", (W, H), (13, 17, 35))
    draw = ImageDraw.Draw(imagen)

    # Fondo decorativo
    for i in range(0, H, 100):
        draw.line((0, i, W, i), fill=(24, 31, 57), width=1)

    # Título superior
    draw.text(
        (35, 55),
        "CURIOSIDADES AL PALO",
        font=texto_font,
        fill=(80, 190, 255)
    )

    # Personaje animado
    x = W // 2 + int(math.sin(t * 1.5) * 35)
    dibujar_personaje(draw, x, 800, t)

    # Texto de escena
    palabras = escena.split()
    lineas = []
    actual = ""

    for palabra in palabras:
        prueba = actual + " " + palabra
        if draw.textbbox((0, 0), prueba, font=titulo_font)[2] > W-70:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba.strip()

    if actual:
        lineas.append(actual)

    y = 250
    for linea in lineas[:5]:
        caja = draw.textbbox((0, 0), linea, font=titulo_font)
        ancho = caja[2] - caja[0]
        draw.text(
            ((W-ancho)//2, y),
            linea,
            font=titulo_font,
            fill="white"
        )
        y += 65

    # Barra inferior
    draw.rectangle((0, H-18, W, H), fill=(35, 40, 65))
    progreso = numero / max(FRAMES-1, 1)
    draw.rectangle(
        (0, H-18, int(W*progreso), H),
        fill=(50, 180, 255)
    )

    return imagen

def main():
    escenas = leer_guion()
    duracion_escena = DURATION / len(escenas)

    proceso = subprocess.Popen([
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "ultrafast",
        "-crf", "23",
        "output/video-sin-audio.mp4"
    ], stdin=subprocess.PIPE)

    for numero in range(FRAMES):
        imagen = crear_frame(numero, escenas, duracion_escena)
        proceso.stdin.write(imagen.tobytes())

    proceso.stdin.close()
    resultado = proceso.wait()

    if resultado != 0:
        raise RuntimeError("FFmpeg no pudo crear el vídeo")

    print("Vídeo visual creado correctamente")

if __name__ == "__main__":
    main()
