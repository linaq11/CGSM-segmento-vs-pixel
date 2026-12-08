"""Primera letra en mayúscula en las entradas de toda leyenda de matplotlib.
Se importa una vez en cada script de figuras; no toca los títulos de leyenda
(empiezan con letras de panel, como "a, b: clase")."""
import matplotlib.legend as _mleg

_ini = _mleg.Legend.__init__


def _ini_mayus(self, *a, **k):
    _ini(self, *a, **k)
    for t in self.get_texts():
        s = t.get_text()
        t.set_text(s[:1].upper() + s[1:])


_mleg.Legend.__init__ = _ini_mayus
