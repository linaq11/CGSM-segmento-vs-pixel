# -*- coding: utf-8 -*-
r"""Variante CGSM del cuaderno UNet++: una red por pliegue k (preregistro PREREGISTRO_cgsm_unetpp.md).
Entrena con los parches de los demás pliegues y de los bloques sin puntos (10 % por bloque como validación), con la
etiqueta label_k<k>, y predice los parches del pliegue k. Mismo marco que la réplica (GDL, UNet++ ResNet-34 ImageNet,
SoftCrossEntropy 0,1 con ignore_index 0, Adam 3e-4, ReduceLROnPlateau). Diferencias declaradas: 3 clases, 10 épocas,
lote 8, precisión mixta 16 bits.
USO: python -X utf8 03_cgsm_entrenar.py --pliegue 1 [--epocas 10]
"""
import csv
import json
import os
import sys
import time
import warnings
from functools import partial
from pathlib import Path

os.environ["PYTHONWARNINGS"] = "ignore"
REPO_ROOT = Path(os.environ.get("CGSM_GDL_REPO", Path(__file__).resolve().parents[4] / "TOOLS" / "geo-deep-learning")); sys.path.insert(0, str(REPO_ROOT))
AQUI = Path(__file__).resolve().parent; D = AQUI / "datos_cgsm"; S = AQUI / "salida_cgsm"; S.mkdir(exist_ok=True)
import lightning as L
import numpy as np
import pandas as pd
import rasterio as rio
import torch

warnings.filterwarnings("ignore")
_torch_load = torch.load
torch.load = lambda *a, **k: _torch_load(*a, **{**k, "weights_only": False})
torch.set_float32_matmul_precision("high")

K = int(sys.argv[sys.argv.index("--pliegue") + 1])
MAX_EPOCHS = int(sys.argv[sys.argv.index("--epocas") + 1]) if "--epocas" in sys.argv else 10
ENCODER = "resnet34"; ENCODER_WEIGHTS = "imagenet"; BATCH_SIZE = 8; LEARNING_RATE = 3e-4; NUM_WORKERS = 2; SEED = 42
CLASS_LABELS = ["sin_dato", "no_manglar", "manglar"]; CLASS_COLORS = ["#000000", "#c6c1b8", "#1b7a3e"]


def main():
    L.seed_everything(SEED, workers=True)
    t = pd.read_csv(D / "parches.csv")
    tst = t[t.pliegue == K]; resto = t[t.pliegue != K]
    bloques = sorted(resto.bloque12.unique()); rng = np.random.default_rng(SEED + K)
    val_bl = set(rng.choice(bloques, size=max(1, int(round(0.1 * len(bloques)))), replace=False).tolist())
    val = resto[resto.bloque12.isin(val_bl)]; trn = resto[~resto.bloque12.isin(val_bl)]
    print(f"pliegue {K}: trn {len(trn)} | val {len(val)} ({len(val_bl)} bloques) | tst {len(tst)}", flush=True)
    raiz = S / f"k{K}"; raiz.mkdir(exist_ok=True)
    for nombre, sub in (("trn", trn), ("val", val), ("tst", tst)):
        with (raiz / f"{nombre}.csv").open("w", newline="") as f:
            w = csv.writer(f, delimiter=";")
            for pid in sub.id:
                w.writerow([f"image/{pid}.tif", f"label_k{K}/{pid}.tif"])
    pixels = []
    for pid in trn.id.sample(min(120, len(trn)), random_state=SEED):
        with rio.open(D / "image" / f"{pid}.tif") as src:
            a = src.read().reshape(3, -1) / 255.0; pixels.append(a[:, a.sum(0) > 0])
    pixels = np.concatenate(pixels, axis=1); MEAN = pixels.mean(axis=1).round(4).tolist(); STD = pixels.std(axis=1).round(4).tolist(); del pixels

    from geo_deep_learning.datamodules.csv_datamodule import CSVDataModule
    from geo_deep_learning.tasks_with_models.segmentation_unetplus import SegmentationUnetPlus
    from segmentation_models_pytorch.losses import SoftCrossEntropyLoss
    from torch.optim import Adam
    from torch.optim.lr_scheduler import ReduceLROnPlateau
    from lightning.pytorch.callbacks import Callback, ModelCheckpoint

    dm = CSVDataModule(batch_size=BATCH_SIZE, num_workers=NUM_WORKERS, mean=MEAN, std=STD, csv_root_folder=str(raiz), patches_root_folder=str(D)); dm.setup()

    class MaskAsLong(torch.nn.Module):
        def __init__(self, loss):
            super().__init__(); self.loss = loss

        def forward(self, y_hat, y):
            return self.loss(y_hat, y.squeeze(1).long())

    hacer_loss = lambda: MaskAsLong(SoftCrossEntropyLoss(smooth_factor=0.1, ignore_index=0))
    model = SegmentationUnetPlus(encoder=ENCODER, weights=ENCODER_WEIGHTS, image_size=(512, 512), in_channels=3, num_classes=3, max_samples=4,
                                 loss=hacer_loss(), optimizer=partial(Adam, lr=LEARNING_RATE), scheduler=partial(ReduceLROnPlateau, mode="min", factor=0.5, patience=4),
                                 scheduler_config={"interval": "epoch", "frequency": 1, "monitor": "val_loss"}, class_labels=CLASS_LABELS, class_colors=CLASS_COLORS)
    historia = []

    class EpochSummary(Callback):
        def on_train_start(self, trainer, pl_module):
            self.t0 = time.time()

        def on_train_epoch_start(self, trainer, pl_module):
            self.b = []

        def on_train_batch_end(self, trainer, pl_module, outputs, batch, batch_idx):
            self.b.append(outputs["loss"].item())

        def on_validation_epoch_end(self, trainer, pl_module):
            if trainer.sanity_checking:
                return
            tl = sum(self.b) / max(len(self.b), 1); vl = float(trainer.callback_metrics["val_loss"])
            historia.append(dict(epoch=trainer.current_epoch, train_loss=tl, val_loss=vl)); print(f"k{K} epoch {trainer.current_epoch:2d} | train {tl:.4f} | val {vl:.4f} | {time.time() - self.t0:6.0f} s", flush=True)

    ck = ModelCheckpoint(dirpath=raiz / "ckpt", filename="best-{epoch:02d}-{val_loss:.4f}", monitor="val_loss", mode="min", save_top_k=1)
    trainer = L.Trainer(max_epochs=MAX_EPOCHS, accelerator="gpu", devices=1, precision="16-mixed", logger=False, callbacks=[ck, EpochSummary()],
                        enable_progress_bar=False, enable_model_summary=False, default_root_dir=raiz, enable_checkpointing=True)
    t0 = time.time(); trainer.fit(model, datamodule=dm); print(f"k{K} entrenamiento {(time.time() - t0) / 60:.1f} min | mejor {ck.best_model_path}", flush=True)
    pd.DataFrame(historia).to_csv(raiz / "historia.csv", index=False)

    # predicción de los parches del pliegue k
    best = SegmentationUnetPlus.load_from_checkpoint(ck.best_model_path, map_location="cuda", loss=hacer_loss()); best.eval().cuda()
    mean = torch.tensor(MEAN).view(3, 1, 1).cuda(); std = torch.tensor(STD).view(3, 1, 1).cuda(); (raiz / "pred").mkdir(exist_ok=True)
    with torch.no_grad():
        for pid in tst.id:
            with rio.open(D / "image" / f"{pid}.tif") as src:
                img = src.read().astype("float32") / 255.0; perfil = src.profile
            x = ((torch.from_numpy(img).cuda() - mean) / std).unsqueeze(0)
            pred = best(x).softmax(1).argmax(1)[0].byte().cpu().numpy(); pred[img.sum(0) == 0] = 0
            perfil.update(count=1, dtype="uint8", nodata=0)
            with rio.open(raiz / "pred" / f"{pid}.tif", "w", **perfil) as dst:
                dst.write(pred, 1)
    json.dump({"pliegue": K, "trn": len(trn), "val": len(val), "tst": len(tst), "mean": MEAN, "std": STD, "best": ck.best_model_path, "epochs": MAX_EPOCHS, "historia": historia}, open(raiz / "resumen.json", "w"), indent=1)
    print(f"k{K} predichos {len(tst)} parches", flush=True)


if __name__ == "__main__":
    main()
