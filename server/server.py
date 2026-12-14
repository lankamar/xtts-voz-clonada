# =============================================================================
# LANKAMAR TTS — Servidor de Síntesis de Voz v2
# =============================================================================
# Autor     : Marcelo Omar Lancry k. (Lankamar)
# Proyecto  : xtts-voz-clonada
# Puerto    : 5001
# Motor     : XTTS v2 (Coqui TTS — fork Idiap)
#
# Novedades v2:
#   - Soporte de múltiples fragmentos de voz para mejor clonación de acento
#   - Parser SSML básico: respeta pausas (<break>) y velocidad (<prosody rate>)
#   - La lista de fragmentos permite que XTTS construya un embedding de voz
#     más robusto, reduciendo la deriva hacia el acento inglés del modelo base
#
# Uso:
#   python server.py
#   Luego abrir: http://127.0.0.1:5001
# =============================================================================

import io
import os
import sys
import traceback

import numpy as np
import soundfile as sf
from flask import Flask, render_template, request, send_file
from TTS.api import TTS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# -----------------------------------------------------------------------------
# Configuración
# -----------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VOZ_DIR  = os.path.join(BASE_DIR, "speakers")

# Lista de fragmentos de voz para clonación.
# XTTS v2 acepta una lista de archivos WAV: construye un embedding promedio
# de todos ellos, lo que da mayor estabilidad al acento y al timbre.
SPEAKER_WAVS = [
    os.path.join(VOZ_DIR, "muestra_01.wav"),
    os.path.join(VOZ_DIR, "muestra_02.wav"),
    os.path.join(VOZ_DIR, "muestra_03.wav"),
    os.path.join(VOZ_DIR, "muestra_04.wav"),
]

# Si no hay fragmentos, fallback a la muestra completa
FALLBACK_WAV = os.path.join(VOZ_DIR, "muestra.wav")

LANGUAGE = "es"
PORT     = 5001

# Frecuencia de muestreo de salida de XTTS v2
SAMPLE_RATE = 24000

from ssml import parsear_ssml  # noqa: E402  (parser SSML separado y probado)

# -----------------------------------------------------------------------------
# Inicialización del modelo
# -----------------------------------------------------------------------------

print("=" * 60)
print("  LANKAMAR TTS v2 — Iniciando...")
print("=" * 60)

wavs_disponibles = [w for w in SPEAKER_WAVS if os.path.exists(w)]
if not wavs_disponibles:
    if os.path.exists(FALLBACK_WAV):
        wavs_disponibles = [FALLBACK_WAV]
        print(f"[VOZ] Usando muestra unica: {FALLBACK_WAV}")
    else:
        print("[ADVERTENCIA] No se encontro ningun archivo de muestra de voz.")
else:
    print(f"[VOZ] Usando {len(wavs_disponibles)} fragmentos de voz para clonacion.")

print("[1/2] Cargando modelo XTTS v2...")

tts = TTS(
    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
    progress_bar=False
)

print("[2/2] Modelo listo.")
print()

# -----------------------------------------------------------------------------
# Aplicación Flask
# -----------------------------------------------------------------------------

app = Flask(__name__, template_folder="../frontend")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/tts", methods=["POST"])
def sintetizar():
    """
    Sintetiza texto plano o SSML a audio WAV.

    Entrada JSON: { "text": "texto o <speak>SSML</speak>" }
    Salida: archivo WAV con la voz clonada.

    Flujo:
      1. Deteccion automatica de SSML vs texto plano
      2. Sintesis segmento por segmento
      3. Insercion de silencios reales para <break>
      4. Concatenacion y devolucion del WAV final
    """
    try:
        data  = request.get_json(silent=True) or {}
        texto = data.get("text", "").strip()

        if not texto:
            return "Error: campo 'text' vacio.", 400

        if not wavs_disponibles:
            return "Error: no hay archivos de muestra de voz configurados.", 500

        print(f"[TTS] Input: \"{texto[:70]}{'...' if len(texto) > 70 else ''}\"")

        segmentos = parsear_ssml(texto)
        print(f"[TTS] {len(segmentos)} segmentos detectados.")

        audio_total = np.array([], dtype=np.float32)

        for i, seg in enumerate(segmentos):
            if seg["type"] == "silence":
                ms       = seg["duration_ms"]
                samples  = int(SAMPLE_RATE * ms / 1000)
                silencio = np.zeros(samples, dtype=np.float32)
                audio_total = np.concatenate([audio_total, silencio])
                print(f"  [{i+1}] Silencio: {ms}ms")

            elif seg["type"] == "text":
                contenido = seg["content"]
                speed     = seg.get("speed", 1.0)

                if not contenido:
                    continue

                print(f"  [{i+1}] Texto (speed={speed:.2f}): \"{contenido[:50]}\"")

                wavs_input = wavs_disponibles if len(wavs_disponibles) > 1 else wavs_disponibles[0]

                muestras = tts.tts(
                    text=contenido,
                    speaker_wav=wavs_input,
                    language=LANGUAGE,
                    speed=speed
                )

                audio_total = np.concatenate([audio_total, np.array(muestras, dtype=np.float32)])

        buffer = io.BytesIO()
        sf.write(buffer, audio_total, samplerate=SAMPLE_RATE,
                 format="WAV", subtype="PCM_16")
        buffer.seek(0)

        print("[TTS] Audio generado correctamente.")
        return send_file(buffer, mimetype="audio/wav")

    except Exception as e:
        # El detalle completo queda en la consola; al navegador solo va un mensaje breve.
        print(f"[ERROR] {e}\n{traceback.format_exc()}")
        return "Error interno al generar el audio. Revisá la consola del servidor.", 500


# -----------------------------------------------------------------------------
# Punto de entrada
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print(f"Servidor disponible en: http://127.0.0.1:{PORT}")
    print("Abri esa URL en tu navegador.")
    print("Para detener: Ctrl + C")
    print()
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=True)
