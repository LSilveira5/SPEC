"""Carrega os módulos de lab_ia/src sem encobrir os homônimos da v1 e da v2 (há um fase3.py em cada parte)."""
import importlib
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
NOMES = ("dados", "diarios", "episodios", "fase1", "fase1_diferencas", "fase2", "fase3", "fase4_grafico", "financiamento")

_caminho = sys.path[:]
_anteriores = {n: sys.modules.pop(n) for n in NOMES if n in sys.modules}
sys.path.insert(0, str(SRC))
try:
    globals().update({n: importlib.import_module(n) for n in NOMES})
finally:
    sys.path[:] = _caminho
    for _n in NOMES:
        sys.modules.pop(_n, None)
    sys.modules.update(_anteriores)
