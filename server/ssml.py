"""Parser SSML básico de LANKAMAR TTS: separado del modelo para poder probarlo sin cargar XTTS."""

import re
import xml.etree.ElementTree as ET

# -----------------------------------------------------------------------------
# Parser SSML básico
# -----------------------------------------------------------------------------

def parsear_ssml(texto_entrada):
    """
    Convierte SSML a una lista de segmentos procesables.

    Cada segmento es un dict con:
        - 'type': 'text' | 'silence'
        - 'content': texto a sintetizar (si es 'text')
        - 'duration_ms': milisegundos de silencio (si es 'silence')
        - 'speed': factor de velocidad (0.5 a 2.0, default 1.0)

    Etiquetas SSML soportadas:
        <speak>         — contenedor raíz, ignorado
        <break>         — inserta silencio. Atributo: time="400ms"
        <prosody rate>  — velocidad. Valores: "slow"|"fast"|"95%"|"1.2"
        <emphasis>      — ignorada (XTTS no tiene control de énfasis)
        <sub alias>     — usa el alias como texto
        <p>, <s>        — añaden pausa natural (como <break time="500ms">)

    Si el texto de entrada NO contiene etiquetas XML, se devuelve el texto
    tal cual como un único segmento de texto con velocidad normal.
    """
    if "<" not in texto_entrada:
        return [{"type": "text", "content": texto_entrada, "speed": 1.0}]

    segmentos = []

    try:
        xml_str = texto_entrada.strip()
        if not xml_str.startswith("<speak"):
            xml_str = f"<speak>{xml_str}</speak>"

        raiz = ET.fromstring(xml_str)
        _extraer_segmentos(raiz, segmentos, speed_actual=1.0)

    except ET.ParseError:
        texto_limpio = re.sub(r"<[^>]+>", " ", texto_entrada)
        texto_limpio = " ".join(texto_limpio.split())
        return [{"type": "text", "content": texto_limpio, "speed": 1.0}]

    return segmentos


def _extraer_segmentos(elemento, segmentos, speed_actual):
    """Recorre el árbol XML recursivamente extrayendo texto y silencios."""

    if elemento.text and elemento.text.strip():
        segmentos.append({
            "type": "text",
            "content": elemento.text.strip(),
            "speed": speed_actual
        })

    for hijo in elemento:
        tag = hijo.tag.lower()

        if tag == "break":
            time_str = hijo.get("time", "250ms")
            ms = _parsear_tiempo(time_str)
            segmentos.append({"type": "silence", "duration_ms": ms})

        elif tag == "prosody":
            rate_attr = hijo.get("rate", "")
            nueva_speed = _parsear_rate(rate_attr, speed_actual)
            _extraer_segmentos(hijo, segmentos, nueva_speed)

        elif tag == "sub":
            alias = hijo.get("alias", "")
            if alias:
                segmentos.append({
                    "type": "text",
                    "content": alias,
                    "speed": speed_actual
                })

        elif tag in ("p", "s"):
            _extraer_segmentos(hijo, segmentos, speed_actual)
            segmentos.append({"type": "silence", "duration_ms": 400})

        else:
            _extraer_segmentos(hijo, segmentos, speed_actual)

        if hijo.tail and hijo.tail.strip():
            segmentos.append({
                "type": "text",
                "content": hijo.tail.strip(),
                "speed": speed_actual
            })


PAUSA_MAXIMA_MS = 10_000


def _parsear_tiempo(time_str):
    """Convierte '400ms' o '0.4s' a milisegundos (0 a 10 000). Si no se entiende, 250."""
    time_str = time_str.strip().lower()
    try:
        if time_str.endswith("ms"):
            ms = int(float(time_str[:-2]))
        elif time_str.endswith("s"):
            ms = int(float(time_str[:-1]) * 1000)
        else:
            return 250
    except ValueError:
        return 250
    return max(0, min(ms, PAUSA_MAXIMA_MS))


def _parsear_rate(rate_str, speed_actual):
    """
    Convierte el atributo rate de <prosody> a un factor numérico.
    Ejemplos: "slow" -> 0.75 | "fast" -> 1.25 | "95%" -> 0.95 | "1.2" -> 1.2
    """
    return max(0.5, min(_rate_sin_limite(rate_str, speed_actual), 2.0))


def _rate_sin_limite(rate_str, speed_actual):
    rate_str = rate_str.strip().lower()
    mapa = {"x-slow": 0.5, "slow": 0.75, "medium": 1.0,
            "fast": 1.25, "x-fast": 1.5}
    if rate_str in mapa:
        return mapa[rate_str]
    if rate_str.endswith("%"):
        try:
            return float(rate_str[:-1]) / 100
        except ValueError:
            pass
    try:
        return float(rate_str)
    except ValueError:
        return speed_actual
