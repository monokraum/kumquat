"""Télécharge le relief de l'horizon autour de l'hélicoptère de la scène de l'Ossau.

La zone à 2 m de `quince/ossau` (8 × 6,5 km autour du sommet) s'arrête à 2 km derrière
l'hélicoptère. Ce script télécharge quatre grilles carrées plus larges, centrées sur le point de vue,
pour que le panorama de `ossau_helicoptere.py` montre du relief jusqu'à l'horizon :

  tres_proche ±6 km, maille 4 m (le relief proche vu vers l'arrière)
  proche     ±12 km, maille 12 m
  moyenne    ±40 km, maille 40 m
  lointaine  ±120 km, maille 120 m

Les grilles font 3000 × 3000 pixels (la plus fine) ou 2000 × 2000 pixels. Elle vient du service WMS-Raster de la Géoplateforme de l'IGN,
en Lambert-93 :
- MNT LiDAR HD (IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93) là où il existe, en France ;
- SRTM3 (ELEVATION.ELEVATIONGRIDCOVERAGE.SRTM3) ailleurs : en Espagne et dans les quelques zones
  françaises que le LiDAR HD ne couvre pas encore.
Le passage de l'une à l'autre est fondu sur quelques pixels. Le RGE ALTI n'est pas utilisé : côté
espagnol, il est comblé par une donnée grossière en paliers, avec un bourrelet le long de la frontière.
Les dalles brutes sont gardées dans `references/ossau/donnees/brut/` pour ne pas les retélécharger. Citer « Source : IGN » en cas de
publication (et NASA pour le SRTM).

Le point de vue est calculé comme dans ossau_helicoptere.py, à partir de
`quince/ossau/donnees/relief_2m.json`, qui n'est que lu. Le résultat va dans
`references/ossau/donnees/horizon.npz` (non versionné) : pour chaque grille, les altitudes en float32
(ligne 0 au nord, sans courbure de la Terre), le coin nord-ouest et la maille.

Avec le Python du système (numpy et Pillow), depuis la racine de Kumquat :
  python3 references/ossau/telecharge_horizon.py [--fraction 0.4] [--force]
"""
import argparse
import io
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
KUMQUAT = os.path.dirname(os.path.dirname(ICI))
WMS = "https://data.geopf.fr/wms-r/wms"
LIDAR = "IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93"
SRTM = "ELEVATION.ELEVATIONGRIDCOVERAGE.SRTM3"
GRILLES = (("tres_proche", 6_000.0, 4.0), ("proche", 12_000.0, 12.0), ("moyenne", 40_000.0, 40.0), ("lointaine", 120_000.0, 120.0))
DALLE = 1000          # pixels par côté de dalle
ALTITUDE_VALIDE = (-100.0, 5000.0)
EROSION = 3           # pixels écartés au bord des zones sans donnée du LiDAR HD
FONDU = 6             # pixels de fondu entre LiDAR HD et SRTM


def options():
    p = argparse.ArgumentParser(prog="telecharge_horizon.py")
    p.add_argument("--ossau", default=os.path.join(os.path.dirname(KUMQUAT), "quince", "ossau"))
    p.add_argument("--sortie", default=os.path.join(ICI, "donnees", "horizon.npz"))
    p.add_argument("--fraction", type=float, default=0.4)
    p.add_argument("--force", action="store_true", help="retélécharge même si le fichier existe")
    return p.parse_args(sys.argv[1:])


def point_de_vue(ossau, fraction):
    with open(os.path.join(ossau, "donnees", "relief_2m.json")) as f:
        meta = json.load(f)
    lac = next(l for l in meta["lacs"] if l["numero"] == 1)  # le plus grand : Bious-Artigues
    sx, sy, _ = meta["sommet_l93"]
    lx, ly = lac["centre_l93"]
    return lx + fraction * (sx - lx), ly + fraction * (sy - ly)


def demande(couche, x0, y0, x1, y1, w, h):
    params = {
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": couche, "STYLES": "",
        "CRS": "EPSG:2154", "BBOX": f"{x0:.3f},{y0:.3f},{x1:.3f},{y1:.3f}",
        "WIDTH": str(w), "HEIGHT": str(h), "FORMAT": "image/geotiff",
    }
    url = WMS + "?" + urllib.parse.urlencode(params)
    for essai in range(4):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                corps = r.read()
                if not r.headers.get("Content-Type", "").startswith("image/"):
                    raise RuntimeError(corps[:300].decode("utf-8", "replace"))
            a = np.array(Image.open(io.BytesIO(corps)), dtype=np.float32)
            if a.shape != (h, w):
                raise RuntimeError(f"dalle de {a.shape} au lieu de {(h, w)}")
            return a
        except Exception as e:  # réseau ou réponse d'erreur du service : on réessaie
            if essai == 3:
                raise
            print(f"  nouvel essai ({e})", flush=True)
            time.sleep(2 + 3 * essai)


def telecharge(couche, x0, y1, maille, n, cache):
    if os.path.exists(cache):
        return np.load(cache)
    z = np.empty((n, n), np.float32)
    travaux = [(r0, c0) for r0 in range(0, n, DALLE) for c0 in range(0, n, DALLE)]

    def une(t):
        r0, c0 = t
        h, w = min(DALLE, n - r0), min(DALLE, n - c0)
        gx, hy = x0 + c0 * maille, y1 - r0 * maille
        z[r0:r0 + h, c0:c0 + w] = demande(couche, gx, hy - h * maille, gx + w * maille, hy, w, h)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(une, travaux))
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    np.save(cache, z)
    return z


def erode(masque, n):
    m = masque.copy()
    for _ in range(n):
        p = np.pad(m, 1, constant_values=True)
        m = m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return m


def floute(a, n):
    """Moyenne glissante séparable sur 2n + 1 pixels, bords prolongés."""
    for axe in (0, 1):
        p = np.pad(a, [(n, n) if i == axe else (0, 0) for i in range(2)], mode="edge")
        c = np.cumsum(p, axis=axe, dtype=np.float64)
        c = np.concatenate([np.zeros_like(np.take(c, [0], axis=axe)), c], axis=axe)
        a = (np.take(c, np.arange(2 * n + 1, c.shape[axe]), axis=axe)
             - np.take(c, np.arange(0, c.shape[axe] - 2 * n - 1), axis=axe)) / (2 * n + 1)
    return a.astype(np.float32)


def grille(nom, demi, maille, oeil, brut):
    n = int(round(2 * demi / maille))
    x0, y1 = oeil[0] - demi, oeil[1] + demi
    t = time.time()
    lidar = telecharge(LIDAR, x0, y1, maille, n, os.path.join(brut, f"lidar_{nom}.npy"))
    srtm = telecharge(SRTM, x0, y1, maille, n, os.path.join(brut, f"srtm_{nom}.npy"))
    if not np.all(np.isfinite(srtm)) or srtm.min() < ALTITUDE_VALIDE[0] or srtm.max() > ALTITUDE_VALIDE[1]:
        raise RuntimeError(f"SRTM {nom} : valeurs hors de {ALTITUDE_VALIDE}")
    valide = np.isfinite(lidar) & (lidar > ALTITUDE_VALIDE[0]) & (lidar < ALTITUDE_VALIDE[1])
    garde = erode(valide, EROSION)
    poids = floute(garde.astype(np.float32), FONDU)
    poids[~garde] = 0.0  # le fondu ne mord jamais sur un pixel sans donnée
    z = srtm + (np.where(garde, lidar, srtm) - srtm) * poids
    print(f"{nom} : {n} × {n} px à {maille:g} m, LiDAR HD sur {100 * garde.mean():.0f} %, "
          f"{z.min():.0f}–{z.max():.0f} m ({time.time() - t:.0f} s)", flush=True)
    return n, x0, y1, z.astype(np.float32)


def main():
    o = options()
    if os.path.exists(o.sortie) and not o.force:
        print(f"{o.sortie} existe déjà (--force pour retélécharger)")
        return
    oeil = point_de_vue(o.ossau, o.fraction)
    print(f"point de vue L93 ({oeil[0]:.0f}, {oeil[1]:.0f})", flush=True)
    donnees = {"oeil_l93": np.array(oeil), "noms": np.array([g[0] for g in GRILLES])}
    for nom, demi, maille in GRILLES:
        n, x0, y1, z = grille(nom, demi, maille, oeil, os.path.join(os.path.dirname(o.sortie), "brut"))
        donnees[f"{nom}_z"] = z
        donnees[f"{nom}_coin"] = np.array([x0, y1])  # coin nord-ouest, bord des pixels
        donnees[f"{nom}_maille"] = np.array(maille)
    os.makedirs(os.path.dirname(o.sortie), exist_ok=True)
    np.savez_compressed(o.sortie, **donnees)
    print(f"{o.sortie} : {os.path.getsize(o.sortie) / 1e6:.0f} Mo")


if __name__ == "__main__":
    main()
