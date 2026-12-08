# -*- coding: utf-8 -*-
r"""Tercera extensión del Informe 2 (PREREGISTRO_redes_3m.md): una red de seis clases por pliegue k y arquitectura.
Mismo marco que 03_cgsm_entrenar.py (GDL, ResNet-34 ImageNet, SoftCrossEntropy 0,1 con ignore_index 0, Adam 3e-4,
ReduceLROnPlateau, 10 épocas, lote 8, 16-mixed). --modelo unetpp usa smp.UnetPlusPlus (la clase de GDL);
--modelo deeplab reemplaza solo el modelo por smp.DeepLabV3Plus con el mismo codificador y pesos.
USO: python -X utf8 06_i2_entrenar.py --modelo unetpp|deeplab --pliegue 1 [--epocas 10]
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
AQUI = Path(__file__).resolve().parent; D = AQUI / "datos_cgsm"
import lightning as L
import numpy as np
import pandas as pd
import rasterio as rio
import torch

warnings.filterwarnings("ignore")
_torch_load = torch.load
torch.load = lambda *a, **k: _torch_load(*a, **{**k, "weights_only": False})
torch.set_float32_matmul_precision("high")

K = int(sys.argv[sys.argv.index("--pliegue") + 1]); MODELO = sys.argv[sys.argv.index("--modelo") + 1]
assert MODELO in ("unetpp", "deeplab")
MAX_EPOCHS = int(sys.argv[sys.argv.index("--epocas") + 1]) if "--epocas" in sys.argv else 10
S = AQUI / "salida_i2" / MODELO; S.mkdir(parents=True, exist_ok=True)
ENCODER = "resnet34"; ENCODER_WEIGHTS = "imagenet"; BATCH_SIZE = 8; LEARNING_RATE = 3e-4; NUM_WORKERS = 2; SEED = 42
CLASS_LABELS = ["sin_dato", "agua", "humedal_herbaceo", "manglar_degradado", "manglar_intacto", "otro", "vegetacion_flotante"]
CLASS_COLORS = ["#000000", "#3b6fb6", "#c9d35a", "#b86b2e", "#1b7a3e", "#c6c1b8", "#7fd3a0"]; NC = 7


def main():
    L.seed_everything(SEED, workers=True)
    t = pd.read_csv(D / "parches.csv")
    tst = t[t.pliegue == K]; resto = t[t.pliegue != K]
    bloques = sorted(resto.bloque12.unique()); rng = np.random.default_rng(SEED + K)
    val_bl = set(rng.choice(bloques, size=max(1, int(round(0.1 * len(bloques)))), replace=False).tolist())
    val = resto[resto.bloque12.isin(val_bl)]; trn = resto[~resto.bloque12.isin(val_bl)]
    print(f"{MODELO} pliegue {K}: trn {len(trn)} | val {len(val)} ({len(val_bl)} bloques) | tst {len(tst)}", flush=True)
    raiz = S / f"k{K}"; raiz.mkdir(exist_ok=True)
    for nombre, sub in (("trn", trn), ("val", val), ("tst", tst)):
        with (raiz / f"{nombre}.csv").open("w", newline="") as f:
            w = csv.writer(f, delimiter=";")
            for pid in sub.id:
                w.writerow([f"image/{pid}.tif", f"label6_k{K}/{pid}.tif"])
    pixels = []
    for pid in trn.id.sample(min(120, len(trn)), random_state=SEED):
        with rio.open(D / "image" / f"{pid}.tif") as src:
            a = src.read().reshape(3, -1) / 255.0; pixels.append(a[:, a.sum(0) > 0])
    pixels = np.concatenate(pixels, axis=1); MEAN = pixels.mean(axis=1).round(4).tolist(); STD = pixels.std(axis=1).round(4).tolist(); del pixels

    import segmentation_models_pytorch as smp
    from geo_deep_learning.datamodules.csv_datamodule import CSVDataModule
    from geo_deep_learning.tasks_with_models.segmentation_unetplus import SegmentationUnetPlus
    from segmentation_models_pytorch.losses import SoftCrossEntropyLoss
    from torch.optim import Adam
    from torch.optim.lr_scheduler import ReduceLROnPlateau
    from lightning.pytorch.callbacks import Callback, ModelCheckpoint

    class SegmentationDeepLab(SegmentationUnetPlus):
        """Misma tarea de GDL; solo cambia el modelo por DeepLabV3+ (mismo codificador y pesos)."""

        def configure_model(self):
            self.model = smp.DeepLabV3Plus(encoder_name=self.encoder, in_channels=self.in_channels, encoder_weights=self.weights, classes=self.num_classes)

    Tarea = SegmentationUnetPlus if MODELO == "unetpp" else SegmentationDeepLab
    dm = CSVDataModule(batch_size=BATCH_SIZE, num_workers=NUM_WORKERS, mean=MEAN, std=STD, csv_root_folder=str(raiz), patches_root_folder=str(D)); dm.setup()
    if MODELO == "deeplab":
        # El ASPP de DeepLabV3+ aplica BatchNorm al promedio global (1 x 1): un último lote de un solo parche (529 = 66 x 8 + 1 en el
        # pliegue 4) rompe el entrenamiento. Se descarta el lote incompleto (drop_last), un parche al azar por época; desviación declarada.
        from torch.utils.data import DataLoader
        dm.train_dataloader = lambda: DataLoader(dm.train_dataset, batch_size=BATCH_SIZE, num_workers=NUM_WORKERS, pin_memory=True, persistent_workers=True, prefetch_factor=2, shuffle=True, drop_last=True)

    class MaskAsLong(torch.nn.Module):
        def __init__(self, loss):
            super().__init__(); self.loss = loss

        def forward(self, y_hat, y):
            return self.loss(y_hat, y.squeeze(1).long())

    hacer_loss = lambda: MaskAsLong(SoftCrossEntropyLoss(smooth_factor=0.1, ignore_index=0))
    model = Tarea(encoder=ENCODER, weights=ENCODER_WEIGHTS, image_size=(512, 512), in_channels=3, num_classes=NC, max_samples=4,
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
            historia.append(dict(epoch=trainer.current_epoch, train_loss=tl, val_loss=vl)); print(f"{MODELO} k{K} epoch {trainer.current_epoch:2d} | train {tl:.4f} | val {vl:.4f} | {time.time() - self.t0:6.0f} s", flush=True)

    ck = ModelCheckpoint(dirpath=raiz / "ckpt", filename="best-{epoch:02d}-{val_loss:.4f}", monitor="val_loss", mode="min", save_top_k=1)
    trainer = L.Trainer(max_epochs=MAX_EPOCHS, accelerator="gpu", devices=1, precision="16-mixed", logger=False, callbacks=[ck, EpochSummary()],
                        enable_progress_bar=False, enable_model_summary=False, default_root_dir=raiz, enable_checkpointing=True)
    t0 = time.time(); trainer.fit(model, datamodule=dm); print(f"{MODELO} k{K} entrenamiento {(time.time() - t0) / 60:.1f} min | mejor {ck.best_model_path}", flush=True)
    pd.DataFrame(historia).to_csv(raiz / "historia.csv", index=False)

    best = Tarea.load_from_checkpoint(ck.best_model_path, map_location="cuda", loss=hacer_loss()); best.eval().cuda()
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
    json.dump({"modelo": MODELO, "pliegue": K, "trn": len(trn), "val": len(val), "tst": len(tst), "mean": MEAN, "std": STD, "best": ck.best_model_path, "epochs": MAX_EPOCHS, "historia": historia}, open(raiz / "resumen.json", "w"), indent=1)
    print(f"{MODELO} k{K} predichos {len(tst)} parches", flush=True)


if __name__ == "__main__":
    main()
