# -*- coding: utf-8 -*-
"""Descarga las dos escenas EMIT L2A RFL del preregistro (reflectancia e incertidumbre no; solo RFL y MASK) a la carpeta indicada en CGSM_EMIT_DIR.
Requiere ~/.netrc de Earthdata. Reanudable: no vuelve a bajar lo que ya existe con tamaño completo.
USO: python -X utf8 00_descargar_emit.py
"""
import os
from pathlib import Path

import earthaccess

D = Path(os.environ.get("CGSM_EMIT_DIR", Path(__file__).resolve().parents[4] / "EMIT")); D.mkdir(exist_ok=True)
IDS = ["EMIT_L2A_RFL_001_20250219T173828_2505012_015", "EMIT_L2A_RFL_001_20250327T163346_2508611_010"]
earthaccess.login(strategy="netrc")
res = earthaccess.search_data(short_name="EMITL2ARFL", temporal=("2025-02-01", "2025-04-30"), bounding_box=(-74.70, 10.70, -74.25, 11.10))
por_id = {r["umm"]["GranuleUR"]: r for r in res}
for gid in IDS:
    r = por_id[gid]
    urls = [u for u in r.data_links() if ("_RFL_" in u or "_MASK_" in u) and "RFLUNCERT" not in u]
    faltan = [u for u in urls if not (D / u.split("/")[-1]).exists()]
    print(gid, "| archivos:", [u.split("/")[-1] for u in urls], "| faltan:", len(faltan), flush=True)
    if faltan:
        earthaccess.download(faltan, str(D))
for f in sorted(D.glob("*.nc")):
    print("%-60s %.2f GB" % (f.name, f.stat().st_size / 1e9))
