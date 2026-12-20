import json
import os
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.8-flash"
MAX_INTENTOS = 5

def generar_guion():
    if not API_KEY:
        raise RuntimeError("Falta la variable GEMINI_API_KEY")

    prompt = """
    Crea un guion original para un YouTube Short del canal
    Curiosidades al Palo.

    Requisitos:
    - Español natural.
    - Duración aproximada: 35-40 segundos.
    - Tema: una curiosidad sorprendente y verificable.
    - Primeros 2 segundos: gancho muy potente.
    - Narración dinámica y fácil de entender.
    - Personajes y escenas adaptables a animación de palitos.
    - Termina con una frase que invite a comentar.
    - No inventes datos ni cifras.

    Devuelve:
    TITULO:
    GANCHO:
    GUION:
    ESCENAS:
    DESCRIPCION:
    """

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent"
    )

    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.8}
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": API_KEY
        },
        method="POST"
    )

    for intento in range(1, MAX_INTENTOS + 1):
        try:
            print(f"Intento {intento}/{MAX_INTENTOS} con Gemini...")

            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))

            texto = result["candidates"][0]["content"]["parts"][0]["text"]
            return texto

        except urllib.error.HTTPError as error:
            detalle = error.read().decode("utf-8", errors="replace")
            print(f"Error HTTP {error.code}: {detalle[:500]}")

            if error.code not in (429, 500, 502, 503, 504):
                raise

        except (urllib.error.URLError, TimeoutError) as error:
            print(f"Error de conexión: {error}")

        if intento < MAX_INTENTOS:
            espera = intento * 10
            print(f"Esperando {espera} segundos antes de reintentar...")
            time.sleep(espera)

    raise RuntimeError("Gemini no respondió después de 5 intentos.")

if __name__ == "__main__":
    guion = generar_guion()
    Path("output").mkdir(exist_ok=True)

    fecha = datetime.now().strftime("%Y-%m-%d")
    archivo = Path("output") / f"guion-{fecha}.md"
    archivo.write_text(guion, encoding="utf-8")

    print("Guion generado correctamente:")
    print(guion)
    print(f"\nGuardado en: {archivo}")
