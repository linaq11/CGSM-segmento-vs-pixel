# -*- coding: utf-8 -*-
"""Coma decimal en las figuras del Informe 2, para que coincidan con el texto en español.

activar() pone los ejes de matplotlib con el separador del español (coma decimal, punto de miles);
num(x, d) da el mismo formato para los rótulos escritos a mano.
"""
import locale

import matplotlib


def activar():
    for nombre in ("es_CO.UTF-8", "es_CO", "Spanish_Colombia"):
        try:
            locale.setlocale(locale.LC_NUMERIC, nombre)
            break
        except locale.Error:
            continue
    else:
        raise RuntimeError("no hay configuración regional en español para la coma decimal")
    matplotlib.rcParams["axes.formatter.use_locale"] = True


def num(x, d):
    return ("%.*f" % (d, x)).replace(".", ",")
