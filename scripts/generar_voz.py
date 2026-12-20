import asyncio
import re
from datetime import datetime
from pathlib import Path
import edge_tts

VOICE = "es-ES-AlvaroNeural"

async def main():
    fecha = datetime.now().strftime("%Y-%m-%d")
    archivo = Path("output") / f"guion-{fecha}.md"

    if not archivo.exists():
        archivos = sorted(Path("output").glob("guion-*.md"))
        if not archivos:
            raise FileNotFoundError("No hay guiones en output/")
        archivo = archivos[-1]

    texto = archivo.read_text(encoding="utf-8")
    match = re.search(
        r"\*\*GUION:\*\*(.*?)(?:\n\s*---|\n\s*\*\*ESCENAS:)",
        texto, re.S | re.I
    )

    if not match:
        raise ValueError("No se encuentra la sección GUION")

    narracion = match.group(1)
    narracion = re.sub(r"\*([^*]+)\*", r"\1", narracion)
    narracion = re.sub(r"\([^)]*\)", "", narracion)
    narracion = re.sub(r"\s+", " ", narracion).strip()

    destino = Path("output") / f"voz-{fecha}.mp3"
    tts = edge_tts.Communicate(
        narracion, VOICE, rate="+8%"
    )
    await tts.save(str(destino))
    print(f"Audio creado: {destino}")

asyncio.run(main())
asyncio.run(main())
