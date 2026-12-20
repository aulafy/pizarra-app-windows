"""The image model does not depend on the text model, which cannot be opened from a folder with accents on Windows."""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))


def test_solo_el_lector_de_imagenes():
    from transformers import AutoImageProcessor
    import analytics.pipeline  # noqa: F401
    import sports.common.team as equipos
    assert equipos.AutoProcessor is AutoImageProcessor
    for f in [*RAIZ.glob("*.py"), *(RAIZ / "analytics").rglob("*.py"), *(RAIZ / "tools").glob("*.py")]:
        usos = re.findall(r"(?<!\.)\bAutoProcessor\b", f.read_text("utf-8"))
        assert not usos, f.name


if __name__ == "__main__":
    test_solo_el_lector_de_imagenes()
    print("carpeta con acentos: OK")
