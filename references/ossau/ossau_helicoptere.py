"""Exporte le pic du Midi d'Ossau vu d'hélicoptère en GLB pour Kumquat.

Le point de vue est un hélicoptère à 1 km au-dessus du sol, aux 40 % du trajet entre le centre du
lac de Bious-Artigues et le sommet. Le GLB a son origine sur ce point, +Y vers le haut et −Z vers le
sommet (à l'horizontale), comme les autres références de Kumquat. Il couvre toute la sphère de visée.

Ce que fait le script :
1. construit la scène Blender de l'Ossau avec le pipeline de référence `quince/ossau`
   (construit_ossau.py) : relief IGN à 2 m en Geometry Nodes, matériaux procéduraux et ciel ;
2. ajoute à cette scène le relief de l'horizon (telecharge_horizon.py) : quatre grilles de 4, 12, 40
   et 120 m de maille, jusqu'à 120 km, avec la courbure de la Terre. Chacune passe sous la grille plus
   fine là où celle-ci existe, et prend le même matériau « Montagne » ;
3. rend un panorama équirectangulaire Cycles depuis le point de vue, sur toute la sphère. Le soleil
   suit la règle de l'orbite validée : 80° à droite de la caméra, 28° au-dessus de l'horizon ;
4. construit un relief allégé sur le tour complet, jusqu'à 8,5 km : une grille polaire autour du
   point de vue, dont le pas grossit avec la distance (--pas, en radians), lue dans le relief à 2 m
   puis dans les grilles de l'horizon. Seuls les triangles visibles depuis le point de vue sont
   gardés, avec une marge de deux cellules ;
5. ajoute un dôme de ciel de 9 km de rayon sur toute la sphère : le relief au-delà de 8,5 km y est
   peint par le panorama ;
6. projette le panorama sur le relief et le dôme depuis le point de vue, avec un matériau non
   éclairé (KHR_materials_unlit), puis exporte le GLB.

Le relief vient de l'IGN (MNT LiDAR HD) et, hors de la couverture LiDAR HD, du SRTM3 diffusé par
l'IGN : citer « Source : IGN » en cas de publication.

Préalables :
- les données de `quince/ossau/donnees/` (python3 ossau/telecharge_relief.py dans quince) ;
- `references/ossau/donnees/horizon.npz` (python3 references/ossau/telecharge_horizon.py).
Le script n'écrit rien dans `quince/` : les images EXR du relief vont dans un dossier temporaire.

Depuis la racine de Kumquat :
  blender -b --factory-startup --python references/ossau/ossau_helicoptere.py -- [options]

  --ossau ../quince/ossau        dossier du pipeline de l'Ossau
  --horizon references/ossau/donnees/horizon.npz
  --sortie references/ossau-helicoptere.glb
  --fraction 0.4                 position sur le trajet lac → sommet
  --hauteur 1000                 hauteur au-dessus du sol, en mètres
  --pas 0.008                    pas angulaire du relief, en radians (≈ 8 m par km de distance)
  --largeur 8192                 largeur du panorama (360°), la hauteur en vaut la moitié
  --echantillons 64              échantillons Cycles
  --maille-rendu 2               maille du relief à 2 m pour le rendu du panorama, en mètres
  --essai                        panorama 2048 px, 16 échantillons, maille 4 m (vérification rapide)
"""
import argparse
import json
import math
import os
import struct
import sys
import tempfile
import time
from types import SimpleNamespace

import bpy
import numpy as np

KUMQUAT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAC = "lac de Bious-Artigues"
LONGITUDES = (-180.0, 180.0)
LATITUDES = (-90.0, 90.0)
RAYON_DOME = 9000.0
RAYON_RELIEF = 8500.0  # distance horizontale maximale du relief maillé : il reste devant le dôme
DISTANCE_PLANCHER = 800.0  # distance 3D minimale estimée entre l'hélicoptère et le relief
TOLERANCE_VISIBILITE = 2.0  # m
MARGE_CELLULES = 2
SOLEIL_ECART, SOLEIL_HAUTEUR = 80.0, 28.0
RAYON_TERRE = 6_371_000.0
REFRACTION = 0.87  # la réfraction atmosphérique courbe les rayons : la chute apparente est réduite
ABAISSEMENT = 2.0  # m : une grille grossière passe sous la grille plus fine qui la recouvre


def milliers(n):
    return f"{n:,}".replace(",", " ")


def options():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="ossau_helicoptere.py")
    p.add_argument("--ossau", default=os.path.join(os.path.dirname(KUMQUAT), "quince", "ossau"))
    p.add_argument("--horizon", default=os.path.join(KUMQUAT, "references", "ossau", "donnees", "horizon.npz"))
    p.add_argument("--sortie", default=os.path.join(KUMQUAT, "references", "ossau-helicoptere.glb"))
    p.add_argument("--fraction", type=float, default=0.4)
    p.add_argument("--hauteur", type=float, default=1000.0)
    p.add_argument("--pas", type=float, default=0.008)
    p.add_argument("--largeur", type=int, default=8192)
    p.add_argument("--echantillons", type=int, default=64)
    p.add_argument("--maille-rendu", type=float, default=2.0)
    p.add_argument("--essai", action="store_true")
    o = p.parse_args(argv)
    if o.essai:
        o.largeur, o.echantillons, o.maille_rendu = 2048, 16, 4.0
    return o


# --- Relief ----------------------------------------------------------------------------------------

class Relief:
    """Grille d'altitudes Lambert-93 (ligne 0 au nord) : altitude en un point, au plus proche ou
    bilinéaire."""

    def __init__(self, emprise, maille, z, nom):
        self.x0, self.y0, self.x1, self.y1 = emprise
        self.maille = maille
        self.z = z
        self.nom = nom
        self.ny, self.nx = z.shape

    def colonne_ligne(self, x, y):
        # Les pixels sont centrés : le pixel 0 couvre [x0, x0 + maille].
        return (x - self.x0) / self.maille - 0.5, (self.y1 - y) / self.maille - 0.5

    def dedans(self, x, y):
        c, r = self.colonne_ligne(x, y)
        return (c >= 0) & (c <= self.nx - 1) & (r >= 0) & (r <= self.ny - 1)

    def dedans_marge(self, x, y, marge):
        """Dans l'emprise, à plus de `marge` mètres du bord."""
        return (x >= self.x0 + marge) & (x <= self.x1 - marge) & (y >= self.y0 + marge) & (y <= self.y1 - marge)

    def proche(self, x, y):
        c, r = self.colonne_ligne(x, y)
        c = np.clip(np.rint(c).astype(np.int64), 0, self.nx - 1)
        r = np.clip(np.rint(r).astype(np.int64), 0, self.ny - 1)
        return self.z[r, c]

    def bilineaire(self, x, y):
        c, r = self.colonne_ligne(x, y)
        c = np.clip(c, 0, self.nx - 1.000001)
        r = np.clip(r, 0, self.ny - 1.000001)
        c0, r0 = np.floor(c).astype(np.int64), np.floor(r).astype(np.int64)
        fc, fr = c - c0, r - r0
        z = self.z
        haut = z[r0, c0] * (1 - fc) + z[r0, c0 + 1] * fc
        bas = z[r0 + 1, c0] * (1 - fc) + z[r0 + 1, c0 + 1] * fc
        return haut * (1 - fr) + bas * fr


class ReliefComposite:
    """Relief à 2 m de quince, puis les grilles de l'horizon de la plus fine à la plus grossière :
    chaque point prend la grille la plus fine qui le couvre. Sans courbure de la Terre."""

    def __init__(self, grilles):
        self.grilles = grilles
        self.maille = grilles[0].maille

    def dedans(self, x, y):
        return self.grilles[-1].dedans(x, y)

    def _lit(self, x, y, methode, jusqua=None):
        x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
        z = np.full(x.shape, np.nan)
        reste = np.ones(x.shape, bool)
        for g in self.grilles[:jusqua]:
            # Une maille de marge : l'interpolation ne lit jamais au-delà du dernier pixel.
            pris = reste & g.dedans_marge(x, y, g.maille)
            if pris.any():
                z[pris] = getattr(g, methode)(x[pris], y[pris])
                reste &= ~pris
        return z

    def proche(self, x, y):
        return self._lit(x, y, "proche")

    def bilineaire(self, x, y, jusqua=None):
        return self._lit(x, y, "bilineaire", jusqua)


def charge_horizon(chemin):
    if not os.path.exists(chemin):
        raise SystemExit(f"{chemin} manque : lancer python3 references/ossau/telecharge_horizon.py")
    d = np.load(chemin)
    grilles = []
    for nom in d["noms"]:
        z = d[f"{nom}_z"]
        x0, y1 = (float(v) for v in d[f"{nom}_coin"])
        maille = float(d[f"{nom}_maille"])
        n = z.shape[0]
        grilles.append(Relief((x0, y1 - n * maille, x0 + n * maille, y1), maille, z, str(nom)))
    return grilles


def chute_courbure(x, y, oeil):
    """Chute apparente du relief due à la courbure de la Terre, vue depuis l'œil."""
    d2 = (x - oeil[0]) ** 2 + (y - oeil[1]) ** 2
    return REFRACTION * d2 / (2 * RAYON_TERRE)


def point_de_vue(meta, relief, opts):
    """Position Lambert-93 de l'hélicoptère et azimut du sommet (degrés, du nord vers l'est)."""
    lac = next(l for l in meta["lacs"] if l["numero"] == 1)  # le plus grand : Bious-Artigues
    sx, sy, sz = meta["sommet_l93"]
    lx, ly = lac["centre_l93"]
    x = lx + opts.fraction * (sx - lx)
    y = ly + opts.fraction * (sy - ly)
    sol = float(relief.bilineaire(np.array([x]), np.array([y]))[0])
    z = sol + opts.hauteur
    azimut = math.degrees(math.atan2(sx - x, sy - y))
    print(f"@@ hélicoptère : L93 ({x:.0f}, {y:.0f}), sol {sol:.0f} m, altitude {z:.0f} m, "
          f"sommet à {math.hypot(sx - x, sy - y):.0f} m, azimut {azimut:.1f}° ({LAC} → sommet)")
    return np.array([x, y, z]), azimut


def grille_polaire(relief, oeil, azimut, pas):
    """Sommets de la grille polaire (lignes = rayons croissants, colonnes = angles de gauche à droite),
    en Lambert-93 : x, y, z et un masque « dans l'emprise »."""
    a = math.radians(azimut)
    avant = np.array([math.sin(a), math.cos(a)])
    droite = np.array([avant[1], -avant[0]])
    # Tour complet : la première et la dernière colonne coïncident (−180° et +180°), aucun
    # triangle n'enjambe le raccord du panorama.
    angles = np.linspace(-math.pi, math.pi, int(math.ceil(2 * math.pi / pas)) + 1)
    rayons = [0.0]
    while rayons[-1] < RAYON_RELIEF:
        r = rayons[-1]
        rayons.append(r + pas * math.hypot(r, DISTANCE_PLANCHER))
    rayons = np.array(rayons[1:-1] + [RAYON_RELIEF])
    dirs = np.outer(np.sin(angles), droite) + np.outer(np.cos(angles), avant)  # (colonnes, 2)
    xy = oeil[:2] + rayons[:, None, None] * dirs[None, :, :]
    x, y = xy[..., 0], xy[..., 1]
    dedans = relief.dedans(x, y)
    z = np.where(dedans, relief.bilineaire(x, y), np.nan)
    print(f"@@ grille polaire : {len(rayons)} rayons jusqu'à {rayons[-1]:.0f} m, {len(angles)} angles, "
          f"{milliers(dedans.sum())} sommets dans l'emprise")
    return x, y, z, dedans


def visibles(relief, oeil, x, y, z, dedans):
    """Sommets vus depuis l'œil : aucun point du relief ne dépasse le segment de plus de 2 m."""
    vis = dedans.copy()
    ix = np.nonzero(dedans)
    px, py, pz = x[ix], y[ix], z[ix]
    dist = np.hypot(px - oeil[0], py - oeil[1])
    libre = np.ones(px.shape, bool)
    d = 0.0
    while True:
        # Le point marche de 2 m en 2 m près de l'œil, puis d'un pas qui grandit avec la distance
        # (2 m par km) ; il s'arrête deux pas avant le sommet visé.
        pas_marche = max(relief.maille, 0.002 * d)
        d += pas_marche
        actif = libre & (d < dist - 2 * pas_marche)
        if not actif.any():
            break
        f = d / dist[actif]
        qx = oeil[0] + (px[actif] - oeil[0]) * f
        qy = oeil[1] + (py[actif] - oeil[1]) * f
        ligne = oeil[2] + (pz[actif] - oeil[2]) * f
        cache = relief.proche(qx, qy) > ligne + TOLERANCE_VISIBILITE
        libre[np.flatnonzero(actif)[cache]] = False
    vis[ix] = libre
    return vis


def dilate(masque, n):
    m = masque.copy()
    for _ in range(n):
        p = np.pad(m, 1)
        m = m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def uv_panorama(local, tris):
    """Coordonnées dans le panorama, par coin de triangle, de la direction qui va de l'œil au point
    (repère local : X à droite, Y vers le sommet, Z vers le haut). Ligne 0 de l'image en bas, comme
    dans Blender. Dans un triangle qui enjambe le raccord arrière, u est déplié d'un tour (l'image
    se répète en largeur). Un coin sur la verticale de l'œil prend la longitude des autres coins."""
    horizontal = np.hypot(local[:, 0], local[:, 1])
    lon = np.degrees(np.arctan2(local[:, 0], local[:, 1]))
    lat = np.degrees(np.arctan2(local[:, 2], horizontal))
    u = ((lon - LONGITUDES[0]) / (LONGITUDES[1] - LONGITUDES[0]))[tris]
    v = ((lat - LATITUDES[0]) / (LATITUDES[1] - LATITUDES[0]))[tris]
    axe = (horizontal < 1e-3)[tris]
    ref = u[np.arange(len(tris)), np.argmax(~axe, axis=1)]
    u = np.where(u - ref[:, None] > 0.5, u - 1, np.where(u - ref[:, None] < -0.5, u + 1, u))
    moyenne = (u * ~axe).sum(1) / np.maximum((~axe).sum(1), 1)
    u = np.where(axe, moyenne[:, None], u)
    return np.stack([u, v], axis=-1)


def vers_local(x, y, z, oeil, azimut):
    a = math.radians(azimut)
    avant = np.array([math.sin(a), math.cos(a)])
    droite = np.array([avant[1], -avant[0]])
    dx, dy = x - oeil[0], y - oeil[1]
    return np.stack([dx * droite[0] + dy * droite[1], dx * avant[0] + dy * avant[1], z - oeil[2]], axis=-1)


def maillage_relief(relief, oeil, azimut, opts):
    t = time.time()
    x, y, z, dedans = grille_polaire(relief, oeil, azimut, opts.pas)
    vis = visibles(relief, oeil, x, y, z, dedans)
    garde = dilate(vis, MARGE_CELLULES) & dedans
    print(f"@@ visibilité : {milliers(vis.sum())} sommets vus sur {milliers(dedans.sum())} ({time.time() - t:.0f} s)")

    nr, nc = x.shape
    index = -np.ones((nr, nc), np.int64)
    index[garde] = np.arange(garde.sum())
    points = vers_local(x[garde], y[garde], z[garde], oeil, azimut)
    # Sommet central, sous l'hélicoptère.
    sol = float(relief.bilineaire(np.array([oeil[0]]), np.array([oeil[1]]))[0])
    centre = len(points)
    points = np.vstack([points, [[0.0, 0.0, sol - oeil[2]]]])

    a, b = index[:-1, :-1], index[:-1, 1:]
    d, c = index[1:, :-1], index[1:, 1:]
    quad = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
    # Vus de dessus, colonnes de gauche à droite et lignes vers l'extérieur : (a, b, c) tourne dans le
    # sens trigonométrique, les faces regardent vers le haut.
    tris = np.concatenate([np.stack([a[quad], b[quad], c[quad]], 1), np.stack([a[quad], c[quad], d[quad]], 1)])
    anneau = index[0]
    ok = (anneau[:-1] >= 0) & (anneau[1:] >= 0)
    eventail = np.stack([np.full(ok.sum(), centre), anneau[1:][ok], anneau[:-1][ok]], 1)
    tris = np.concatenate([tris, eventail])
    print(f"@@ relief : {milliers(len(points))} sommets, {milliers(len(tris))} triangles")
    return points, tris


def maillage_dome():
    lon = np.radians(np.arange(LONGITUDES[0], LONGITUDES[1] + 0.1, 5.0))
    lat = np.radians(np.arange(LATITUDES[0], LATITUDES[1] + 0.1, 5.0))
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    points = RAYON_DOME * np.stack([np.cos(LA) * np.sin(LO), np.cos(LA) * np.cos(LO), np.sin(LA)], -1).reshape(-1, 3)
    n = len(lon)
    i, j = np.meshgrid(np.arange(len(lat) - 1), np.arange(n - 1), indexing="ij")
    a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
    tris = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    # Faces tournées vers l'œil, à l'intérieur du dôme.
    p = points[tris]
    normale = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    dehors = (normale * p.mean(1)).sum(1) > 0
    tris[dehors] = tris[dehors][:, ::-1]
    # Aux deux pôles, les sommets d'une même latitude se confondent : on retire les triangles plats.
    p = points[tris]
    aire = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
    return points, tris[aire > 1e-3]


def objet_maillage(nom, points, tris, materiau):
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(points))
    me.vertices.foreach_set("co", points.astype(np.float32).ravel())
    me.loops.add(tris.size)
    me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
    me.polygons.add(len(tris))
    me.polygons.foreach_set("loop_start", np.arange(0, tris.size, 3, dtype=np.int32))
    me.update(calc_edges=True)
    uv = uv_panorama(points, tris)
    couche = me.uv_layers.new(name="Panorama")
    couche.data.foreach_set("uv", uv.astype(np.float32).ravel())
    me.validate()
    me.materials.append(materiau)
    ob = bpy.data.objects.new(nom, me)
    return ob


def materiau_panorama(nom, image):
    """Image branchée directement sur la sortie : l'exporteur glTF en fait un matériau non éclairé.
    L'image se répète en largeur, pour les triangles qui enjambent le raccord arrière."""
    mat = bpy.data.materials.new(nom)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.extension = 'REPEAT'
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs["Color"], out.inputs["Surface"])
    return mat


# --- Relief de l'horizon dans la scène Cycles ------------------------------------------------------

def altitudes_horizon(composite, k, oeil):
    """Altitudes de la grille d'horizon k (ligne 0 au nord), courbure comprise. Là où une grille plus
    fine existe, l'altitude devient le minimum du relief plus fin sur la cellule, moins
    ABAISSEMENT : la grille grossière passe dessous et reste cachée."""
    g = composite.grilles[k]
    xs = g.x0 + (np.arange(g.nx) + 0.5) * g.maille
    ys = g.y1 - (np.arange(g.ny) + 0.5) * g.maille
    X, Y = np.meshgrid(xs, ys)
    z = g.z.astype(np.float64) - chute_courbure(X, Y, oeil)
    fines = composite.grilles[:k]
    sous = np.zeros(X.shape, bool)
    for f in fines:
        sous |= f.dedans_marge(X, Y, g.maille)
    ix = np.nonzero(sous)
    if len(ix[0]):
        x, y = X[ix], Y[ix]
        mini = np.full(x.shape, np.inf)
        # Échantillons espacés d'une maille de la grille fine voisine, sur ±1 maille grossière.
        pas_fin = composite.grilles[k - 1].maille
        n = int(math.ceil(g.maille / pas_fin))
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                qx, qy = x + i * g.maille / n, y + j * g.maille / n
                zf = composite.bilineaire(qx, qy, jusqua=k)
                courbe = np.where(composite.grilles[0].dedans_marge(qx, qy, composite.grilles[0].maille),
                                  0.0, chute_courbure(qx, qy, oeil))
                mini = np.minimum(mini, np.where(np.isnan(zf), np.inf, zf - courbe))
        z[ix] = np.where(np.isfinite(mini), mini - ABAISSEMENT, z[ix])
    return z.astype(np.float32)


def ecrit_exr(scene, nom, z, chemin):
    """Image EXR 32 bits au format de construit_ossau : R l'altitude, G et B à zéro (pas d'eau)."""
    ny, nx = z.shape
    rgba = np.zeros((ny, nx, 4), np.float32)
    rgba[..., 0] = z
    rgba[..., 3] = 1.0
    rgba = np.ascontiguousarray(rgba[::-1])  # Blender range les lignes du bas (sud) vers le haut
    tmp = bpy.data.images.new(f"{nom} (écriture)", nx, ny, alpha=True, float_buffer=True)
    tmp.pixels.foreach_set(rgba.ravel())
    reglages = scene.render.image_settings
    reglages.file_format = 'OPEN_EXR'
    reglages.color_mode = 'RGBA'
    reglages.color_depth = '32'
    reglages.exr_codec = 'ZIP'
    tmp.save_render(chemin, scene=scene)
    bpy.data.images.remove(tmp)
    img = bpy.data.images.load(chemin)
    img.name = nom
    img.colorspace_settings.name = 'Non-Color'
    return img


def objets_horizon(co, scene, composite, oeil, sommet_l93, dossier):
    montagne = bpy.data.materials["Montagne"]
    eau = bpy.data.materials["Eau"]
    for k in range(1, len(composite.grilles)):
        g = composite.grilles[k]
        t = time.time()
        z = altitudes_horizon(composite, k, oeil)
        img = ecrit_exr(scene, f"Horizon {g.nom}", z, os.path.join(dossier, f"horizon_{g.nom}.exr"))
        meta = {"emprise_l93": [g.x0, g.y0, g.x1, g.y1], "sommet_l93": sommet_l93}
        reglages = SimpleNamespace(maille_ecran=g.maille * 4, maille_rendu=g.maille)
        ob = co.objet_relief(scene, meta, img, reglages, montagne, eau)
        ob.name = f"Horizon {g.nom}"
        mod = ob.modifiers[0]
        for item in mod.node_group.interface.items_tree:
            if getattr(item, "in_out", None) == 'INPUT' and item.name in ("Maille écran", "Maille rendu"):
                item.max_value = 1000.0  # le groupe de quince plafonne la maille à 100 m
        co.regle_entree(mod, "Maille écran", g.maille * 4)
        co.regle_entree(mod, "Maille rendu", g.maille)
        print(f"@@ horizon {g.nom} : {g.nx} × {g.ny} à {g.maille:g} m, "
              f"{z.min():.0f}–{z.max():.0f} m ({time.time() - t:.0f} s)")


def bride_verticalement(chemin):
    """Échantillonneurs du GLB : répétition en largeur (raccord arrière), bord prolongé en hauteur.
    L'exporteur glTF applique la même répétition aux deux axes ; en hauteur, le filtrage mêlerait
    le haut et le bas du panorama au zénith et au nadir."""
    with open(chemin, "rb") as f:
        donnees = f.read()
    taille_json = struct.unpack_from("<I", donnees, 12)[0]
    gltf = json.loads(donnees[20:20 + taille_json])
    for s in gltf.get("samplers", []):
        s["wrapS"], s["wrapT"] = 10497, 33071  # REPEAT, CLAMP_TO_EDGE
    texte = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode()
    texte += b" " * (-len(texte) % 4)
    reste = donnees[20 + taille_json:]
    total = 12 + 8 + len(texte) + len(reste)
    with open(chemin, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(texte), b"JSON"))
        f.write(texte)
        f.write(reste)


# --- Panorama -------------------------------------------------------------------------------------

def rend_panorama(co, opts, composite, oeil, azimut, sommet, dossier):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Ossau"
    meta, z, lac = co.charge_donnees()
    co.DONNEES = dossier  # l'image EXR du relief est écrite ici, pas dans quince
    hauteur = int(round(opts.largeur * (LATITUDES[1] - LATITUDES[0]) / (LONGITUDES[1] - LONGITUDES[0])))
    reglages = SimpleNamespace(maille_ecran=8.0, maille_rendu=opts.maille_rendu,
                               echantillons=opts.echantillons, resolution=f"{opts.largeur}x{hauteur}")
    img, _ = co.image_relief(scene, meta, z, lac)
    del z, lac
    co.reglages_rendu(scene, reglages)
    co.objet_relief(scene, meta, img, reglages, co.materiau_montagne(co.groupe_couleurs()), co.materiau_eau())
    objets_horizon(co, scene, composite, oeil, meta["sommet_l93"], dossier)
    ciel = co.monde(scene)
    # Règle de l'orbite : soleil à l'azimut de la caméra autour du sommet + 80°.
    position = math.degrees(math.atan2(oeil[0] - sommet[0], oeil[1] - sommet[1]))
    ciel.sun_rotation = math.radians(position + SOLEIL_ECART)
    ciel.sun_elevation = math.radians(SOLEIL_HAUTEUR)
    print("@@ appareil de rendu :", co.gpu(scene))

    cam = bpy.data.objects.new("Panorama hélicoptère", bpy.data.cameras.new("Panorama hélicoptère"))
    scene.collection.objects.link(cam)
    cam.data.type = 'PANO'
    cam.data.panorama_type = 'EQUIRECTANGULAR'
    cam.data.longitude_min, cam.data.longitude_max = (math.radians(v) for v in LONGITUDES)
    cam.data.latitude_min, cam.data.latitude_max = (math.radians(v) for v in LATITUDES)
    cam.data.clip_start, cam.data.clip_end = 1.0, 400_000.0
    # Repère de construit_ossau : origine à la verticale du sommet, Z l'altitude. Tournée de 90°
    # autour de X, la caméra regarde +Y ; la rotation autour de Z la tourne vers l'azimut voulu.
    cam.location = (oeil[0] - sommet[0], oeil[1] - sommet[1], oeil[2])
    cam.rotation_euler = (math.radians(90.0), 0.0, -math.radians(azimut))
    scene.camera = cam

    chemin = os.path.join(dossier, "panorama.jpg")
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.quality = 90
    scene.render.filepath = chemin
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"@@ panorama {opts.largeur} × {hauteur}, {opts.echantillons} échantillons, maille "
          f"{opts.maille_rendu:g} m : {time.time() - t:.0f} s, {os.path.getsize(chemin) / 1e6:.1f} Mo")
    return chemin


def main():
    opts = options()
    t0 = time.time()
    sys.path.insert(0, os.path.abspath(opts.ossau))
    sys.dont_write_bytecode = True  # pas de __pycache__ dans quince
    import construit_ossau as co

    with open(os.path.join(co.DONNEES, "relief_2m.json")) as f:
        meta = json.load(f)
    fin = Relief(meta["emprise_l93"], meta["maille_m"], np.load(os.path.join(co.DONNEES, "relief_2m.npy")), "2 m")
    composite = ReliefComposite([fin] + charge_horizon(opts.horizon))
    oeil, azimut = point_de_vue(meta, fin, opts)
    sommet = np.array(meta["sommet_l93"])
    points, tris = maillage_relief(composite, oeil, azimut, opts)
    dome_points, dome_tris = maillage_dome()

    with tempfile.TemporaryDirectory(prefix="ossau-helicoptere-") as dossier:
        chemin = rend_panorama(co, opts, composite, oeil, azimut, sommet, dossier)
        del composite, fin

        export = bpy.context.scene  # sans fenêtre, l'exporteur part de la scène courante
        image = bpy.data.images.load(chemin)
        image.name = "Panorama Ossau"
        image.pack()
        relief_ob = objet_maillage("Relief Ossau", points, tris, materiau_panorama("Relief Ossau", image))
        dome_ob = objet_maillage("Ciel Ossau", dome_points, dome_tris, materiau_panorama("Ciel Ossau", image))
        for ob in (relief_ob, dome_ob):
            export.collection.objects.link(ob)
        for ob in bpy.context.view_layer.objects:
            ob.select_set(ob in (relief_ob, dome_ob))
        bpy.context.view_layer.objects.active = relief_ob
        sortie = os.path.abspath(opts.sortie)
        bpy.ops.export_scene.gltf(
            filepath=sortie, export_format='GLB', use_selection=True, export_apply=False, export_yup=True,
            export_texcoords=True, export_normals=False, export_tangents=False, export_materials='EXPORT',
            export_image_format='AUTO', export_vertex_color='NONE', export_attributes=False,
            export_cameras=False, export_lights=False, export_extras=False,
            export_draco_mesh_compression_enable=False)
    bride_verticalement(sortie)
    print(f"@@ GLB : {sortie} ({os.path.getsize(sortie) / 1e6:.1f} Mo), "
          f"{milliers(len(tris) + len(dome_tris))} triangles, en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
