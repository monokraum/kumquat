"""Exporte le pic du Midi d'Ossau vu d'hélicoptère en GLB pour Kumquat.

Le point de vue est un hélicoptère à 1 km au-dessus du sol, aux 40 % du trajet entre le centre du
lac de Bious-Artigues et le sommet. Le GLB a son origine sur ce point, +Y vers le haut et −Z vers le
sommet (à l'horizontale), comme les autres références de Kumquat.

Ce que fait le script :
1. construit la scène Blender de l'Ossau avec le pipeline de référence `quince/ossau`
   (construit_ossau.py) : relief IGN en Geometry Nodes, matériaux procéduraux et ciel ;
2. rend un panorama équirectangulaire Cycles depuis le point de vue, sur le demi-tour avant
   (longitude −90° à +90°, latitude −90° à +45°). Le soleil suit la règle de l'orbite validée :
   80° à droite de la caméra, 28° au-dessus de l'horizon ;
3. construit un relief allégé : une grille polaire autour du point de vue, dont le pas grossit avec
   la distance (--pas, en radians), lue dans le relief à 2 m. Seuls les triangles visibles depuis
   le point de vue sont gardés, avec une marge de deux cellules ;
4. ajoute un dôme de ciel de 9 km de rayon sur le même demi-tour avant ;
5. projette le panorama sur le relief et le dôme depuis le point de vue, avec un matériau non
   éclairé (KHR_materials_unlit), puis exporte le GLB.

Le relief vient de l'IGN, MNT LiDAR HD : citer « Source : IGN » en cas de publication.

Préalable : les données de `quince/ossau/donnees/` (python3 ossau/telecharge_relief.py dans quince).
Le script n'écrit rien dans `quince/` : l'image EXR du relief va dans un dossier temporaire.

Depuis la racine de Kumquat :
  blender -b --factory-startup --python references/ossau/ossau_helicoptere.py -- [options]

  --ossau ../quince/ossau        dossier du pipeline de l'Ossau
  --sortie references/ossau-helicoptere.glb
  --fraction 0.4                 position sur le trajet lac → sommet
  --hauteur 1000                 hauteur au-dessus du sol, en mètres
  --pas 0.006                    pas angulaire du relief, en radians (≈ 6 m par km de distance)
  --largeur 4096                 largeur du panorama (180°), la hauteur couvre 135°
  --echantillons 64              échantillons Cycles
  --maille-rendu 2               maille du relief pour le rendu du panorama, en mètres
  --essai                        panorama 1024 px, 16 échantillons, maille 4 m (vérification rapide)
"""
import argparse
import json
import math
import os
import sys
import tempfile
import time
from types import SimpleNamespace

import bpy
import numpy as np

KUMQUAT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAC = "lac de Bious-Artigues"
LONGITUDES = (-90.0, 90.0)
LATITUDES = (-90.0, 45.0)
RAYON_DOME = 9000.0
DISTANCE_PLANCHER = 800.0  # distance 3D minimale estimée entre l'hélicoptère et le relief
TOLERANCE_VISIBILITE = 2.0  # m
MARGE_CELLULES = 2
SOLEIL_ECART, SOLEIL_HAUTEUR = 80.0, 28.0


def milliers(n):
    return f"{n:,}".replace(",", " ")


def options():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="ossau_helicoptere.py")
    p.add_argument("--ossau", default=os.path.join(os.path.dirname(KUMQUAT), "quince", "ossau"))
    p.add_argument("--sortie", default=os.path.join(KUMQUAT, "references", "ossau-helicoptere.glb"))
    p.add_argument("--fraction", type=float, default=0.4)
    p.add_argument("--hauteur", type=float, default=1000.0)
    p.add_argument("--pas", type=float, default=0.006)
    p.add_argument("--largeur", type=int, default=4096)
    p.add_argument("--echantillons", type=int, default=64)
    p.add_argument("--maille-rendu", type=float, default=2.0)
    p.add_argument("--essai", action="store_true")
    o = p.parse_args(argv)
    if o.essai:
        o.largeur, o.echantillons, o.maille_rendu = 1024, 16, 4.0
    return o


# --- Relief ----------------------------------------------------------------------------------------

class Relief:
    """Relief IGN à 2 m : altitude en un point Lambert-93, au plus proche ou bilinéaire."""

    def __init__(self, meta, z):
        self.x0, self.y0, self.x1, self.y1 = meta["emprise_l93"]
        self.maille = meta["maille_m"]
        self.z = z
        self.ny, self.nx = z.shape

    def colonne_ligne(self, x, y):
        # Les pixels sont centrés : le pixel 0 couvre [x0, x0 + maille].
        return (x - self.x0) / self.maille - 0.5, (self.y1 - y) / self.maille - 0.5

    def dedans(self, x, y):
        c, r = self.colonne_ligne(x, y)
        return (c >= 0) & (c <= self.nx - 1) & (r >= 0) & (r <= self.ny - 1)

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
    angles = np.linspace(-math.pi / 2, math.pi / 2, int(math.ceil(math.pi / pas)) + 1)
    coins = np.array([[relief.x0, relief.y0], [relief.x0, relief.y1], [relief.x1, relief.y0], [relief.x1, relief.y1]])
    rmax = np.hypot(*(coins - oeil[:2]).T).max()
    rayons = [0.0]
    while rayons[-1] < rmax:
        r = rayons[-1]
        rayons.append(r + pas * math.hypot(r, DISTANCE_PLANCHER))
    rayons = np.array(rayons[1:])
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
    pas_marche = relief.maille
    n = int(math.ceil(dist.max() / pas_marche))
    libre = np.ones(px.shape, bool)
    for i in range(1, n):
        # Le point marche de 2 m en 2 m, et s'arrête à 4 m avant le sommet visé.
        d = i * pas_marche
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


def uv_panorama(local):
    """Coordonnées dans le panorama de la direction qui va de l'œil au point (repère local :
    X à droite, Y vers le sommet, Z vers le haut). Ligne 0 de l'image en bas, comme dans Blender."""
    lon = np.degrees(np.arctan2(local[:, 0], local[:, 1]))
    lat = np.degrees(np.arctan2(local[:, 2], np.hypot(local[:, 0], local[:, 1])))
    u = (lon - LONGITUDES[0]) / (LONGITUDES[1] - LONGITUDES[0])
    v = (lat - LATITUDES[0]) / (LATITUDES[1] - LATITUDES[0])
    return np.stack([u, v], axis=1)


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
    # Au pôle bas, les sommets d'une même latitude se confondent : on retire les triangles plats.
    p = points[tris]
    aire = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
    return points, tris[aire > 1e-3]


def objet_maillage(nom, points, tris, materiau, uv_points=None):
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(points))
    me.vertices.foreach_set("co", points.astype(np.float32).ravel())
    me.loops.add(tris.size)
    me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
    me.polygons.add(len(tris))
    me.polygons.foreach_set("loop_start", np.arange(0, tris.size, 3, dtype=np.int32))
    me.update(calc_edges=True)
    uv = uv_panorama(points if uv_points is None else uv_points)
    couche = me.uv_layers.new(name="Panorama")
    couche.data.foreach_set("uv", uv[tris.ravel()].astype(np.float32).ravel())
    me.validate()
    me.materials.append(materiau)
    ob = bpy.data.objects.new(nom, me)
    return ob


def materiau_panorama(nom, image):
    """Image branchée directement sur la sortie : l'exporteur glTF en fait un matériau non éclairé."""
    mat = bpy.data.materials.new(nom)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.extension = 'EXTEND'
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs["Color"], out.inputs["Surface"])
    return mat


# --- Panorama -------------------------------------------------------------------------------------

def rend_panorama(co, opts, oeil, azimut, sommet, dossier):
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
    cam.data.clip_start, cam.data.clip_end = 1.0, 100000.0
    # Repère de construit_ossau : origine à la verticale du sommet, Z l'altitude. Tournée de 90°
    # autour de X, la caméra regarde +Y ; la rotation autour de Z la tourne vers l'azimut voulu.
    cam.location = (oeil[0] - sommet[0], oeil[1] - sommet[1], oeil[2])
    cam.rotation_euler = (math.radians(90.0), 0.0, -math.radians(azimut))
    scene.camera = cam

    chemin = os.path.join(dossier, "panorama.jpg")
    scene.render.image_settings.file_format = 'JPEG'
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
    relief = Relief(meta, np.load(os.path.join(co.DONNEES, "relief_2m.npy")))
    oeil, azimut = point_de_vue(meta, relief, opts)
    sommet = np.array(meta["sommet_l93"])
    points, tris = maillage_relief(relief, oeil, azimut, opts)
    dome_points, dome_tris = maillage_dome()
    del relief

    with tempfile.TemporaryDirectory(prefix="ossau-helicoptere-") as dossier:
        chemin = rend_panorama(co, opts, oeil, azimut, sommet, dossier)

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
    print(f"@@ GLB : {sortie} ({os.path.getsize(sortie) / 1e6:.1f} Mo), "
          f"{milliers(len(tris) + len(dome_tris))} triangles, en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
