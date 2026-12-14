import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))

from ssml import _parsear_rate, _parsear_tiempo, parsear_ssml  # noqa: E402


def test_texto_plano_es_un_segmento():
    assert parsear_ssml("Hola, ¿cómo estás?") == [{"type": "text", "content": "Hola, ¿cómo estás?", "speed": 1.0}]


def test_pausas_y_velocidad():
    segs = parsear_ssml('<speak>Uno.<break time="400ms"/><prosody rate="slow">dos</prosody></speak>')
    assert {"type": "silence", "duration_ms": 400} in segs
    assert {"type": "text", "content": "dos", "speed": 0.75} in segs


def test_valores_raros_no_rompen():
    assert _parsear_tiempo("abcms") == 250
    assert _parsear_tiempo("-500ms") == 0
    assert _parsear_tiempo("99s") == 10_000
    assert _parsear_rate("-3", 1.0) == 0.5
    assert _parsear_rate("300%", 1.0) == 2.0
    assert _parsear_rate("raro", 1.2) == 1.2


def test_sub_alias():
    segs = parsear_ssml('<speak><sub alias="enfermería">enf.</sub></speak>')
    assert any(s.get("content") == "enfermería" for s in segs)
