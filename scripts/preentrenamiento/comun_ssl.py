# -*- coding: utf-8 -*-
"""Piezas comunes de 11_pretexto.py y 12_ajuste.py (PREREGISTRO_ssl_cgsm.md): red, normalización, aumentos y bucle."""
from pathlib import Path

import numpy as np
import torch
import torchvision

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "datos_cgsm"; MODELOS = AQUI / "modelos"; MODELOS.mkdir(exist_ok=True)
DEV = "cuda" if torch.cuda.is_available() else "cpu"
SEMILLA_RED = 20261106


def red(n_clases):
    """ResNet18 de torchvision con conv1 de 24 canales, núcleo 3, paso 1 y relleno 1 (parches de 24 px)."""
    m = torchvision.models.resnet18(num_classes=n_clases)
    m.conv1 = torch.nn.Conv2d(24, 64, kernel_size=3, stride=1, padding=1, bias=False)
    return m


def estadisticos(arr, idx, trozo=2000):
    """Media y desviación por canal sobre los píxeles válidos (> 0) de arr[idx], por trozos en la GPU."""
    s = torch.zeros(24, dtype=torch.float64, device=DEV); s2 = torch.zeros_like(s); n = torch.zeros_like(s)
    for i in range(0, len(idx), trozo):
        x = torch.from_numpy(np.asarray(arr[np.sort(idx[i:i + trozo])]).astype(np.float32)).to(DEV).double()
        v = (x > 0).double()
        s += (x * v).sum((0, 2, 3)); s2 += (x * x * v).sum((0, 2, 3)); n += v.sum((0, 2, 3))
    media = s / n
    return media.float(), torch.sqrt(s2 / n - media ** 2).float()


def a_gpu(arr, idx, media, desv, trozo=2000):
    """arr[idx] normalizado como float16 en la GPU; los píxeles inválidos (0) quedan en 0, es decir en la media."""
    orden = np.argsort(idx); out = torch.empty((len(idx), 24, arr.shape[2], arr.shape[3]), dtype=torch.float16, device=DEV)
    for i in range(0, len(idx), trozo):
        sel = orden[i:i + trozo]
        x = torch.from_numpy(np.asarray(arr[idx[sel]]).astype(np.float32)).to(DEV)
        z = (x - media[None, :, None, None]) / desv[None, :, None, None]
        out[torch.from_numpy(sel).to(DEV)] = torch.where(x > 0, z, torch.zeros_like(z)).half()
    return out


def aumentar(x, g):
    """Uno de los 8 giros y rotaciones de 90°, sorteado por lote."""
    t = int(torch.randint(0, 8, (1,), generator=g))
    if t >= 4:
        x = torch.flip(x, dims=(3,))
    return torch.rot90(x, t % 4, dims=(2, 3))


def entrenar(m, X, y, epocas, lote, lr, semilla, eval_fn=None):
    """Adam, entropía cruzada sin pesos, épocas fijas. Devuelve la pérdida media por época (y eval_fn si se da)."""
    g = torch.Generator().manual_seed(semilla); opt = torch.optim.Adam(m.parameters(), lr=lr); ce = torch.nn.CrossEntropyLoss()
    curva = []
    for ep in range(epocas):
        m.train(); perm = torch.randperm(len(X), generator=g).to(DEV); perdidas = []
        for i in range(0, len(X), lote):
            b = perm[i:i + lote]
            if len(b) < 2:                    # BatchNorm no admite un lote de 1 en entrenamiento
                continue
            opt.zero_grad(); loss = ce(m(aumentar(X[b].float(), g)), y[b]); loss.backward(); opt.step(); perdidas.append(loss.item())
        curva.append(dict(epoca=ep + 1, perdida=float(np.mean(perdidas)), **(eval_fn() if eval_fn else {})))
    return curva


@torch.no_grad()
def predecir(m, X, lote=1024):
    m.eval()
    return torch.cat([m(X[i:i + lote].float()).argmax(1) for i in range(0, len(X), lote)]).cpu().numpy()
