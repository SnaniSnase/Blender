"""Dark dreamcore : « Personne n'a éteint ».
Couloir d'école inondé, la nuit. Les néons s'éteignent un par un, du fond vers nous.
Construit toute la scène (décor, 3 caméras, lumières, clés) et enregistre le .blend.

    bvenv/bin/python couloir_build.py -- --sortie couloir.blend

Scène écrite à 24 i/s, 240 images (10 s). Blender 5.2.
"""
import bpy, bmesh, sys, math, random
from mathutils import Vector, Euler
from bpy_extras import anim_utils

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = argv[argv.index("--sortie") + 1] if "--sortie" in argv else "couloir.blend"

REG = dict(
    larg=2.4, haut=2.7, long=26.0, eau=0.035,
    # (y, puissance relative, angle en degrés, image d'extinction ; None = mort depuis toujours)
    neons=[
        (2.4, 1.00, 2.0, 176),
        (6.9, 0.82, -3.5, 150),
        (11.6, 1.12, 1.0, 122),
        (15.5, 0.0, 9.0, None),   # celui-là pend de travers et n'a jamais marché
        (19.8, 0.90, -2.5, 52),
        (23.6, 1.18, 3.0, 20),
    ],
    watts_neon=30.0, vert=(0.72, 1.0, 0.84), chaud=(1.0, 0.50, 0.18),
    porte_ferme=(196, 219),
)
rnd = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 240
col = bpy.data.collections.new("Couloir"); sc.collection.children.link(col)


# ---------- outils ----------
def boite(nom, centre, taille, mat, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(nom); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * taille[0], v.co.y * taille[1], v.co.z * taille[2]))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nom, me); col.objects.link(ob)
    ob.location = centre; ob.rotation_euler = Euler(rot)
    ob.data.materials.append(mat)
    return ob


def mat_base(nom):
    m = bpy.data.materials.new(nom)
    if not m.node_tree or not m.node_tree.nodes:
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, nt, b


def constantes(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'


def lineaires(idblock):
    ad = idblock.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'


# ---------- matières ----------
def mat_mur():
    """Bas carrelé vert d'eau, haut en peinture jaunie, coulures et salissures."""
    m, nt, b = mat_base("mur")
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    # carrelage : 15 cm, joints sombres
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.15
    br.inputs["Row Height"].default_value = 0.15
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Color1"].default_value = (0.20, 0.33, 0.29, 1)
    br.inputs["Color2"].default_value = (0.15, 0.27, 0.25, 1)
    br.inputs["Mortar"].default_value = (0.03, 0.035, 0.03, 1)
    # les murs sont des boîtes : on déplie (y, z) pour les murs latéraux
    comb = N.new("ShaderNodeCombineXYZ")
    add = N.new("ShaderNodeMath"); add.operation = 'ADD'
    L.new(sep.outputs["X"], add.inputs[0]); L.new(sep.outputs["Y"], add.inputs[1])
    L.new(add.outputs[0], comb.inputs["X"]); L.new(sep.outputs["Z"], comb.inputs["Y"])
    L.new(comb.outputs[0], br.inputs["Vector"])
    # peinture jaunie + taches
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3
    nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.38; rp.color_ramp.elements[0].color = (0.26, 0.24, 0.13, 1)
    rp.color_ramp.elements[1].position = 0.70; rp.color_ramp.elements[1].color = (0.56, 0.53, 0.36, 1)
    L.new(nz.outputs["Fac"], rp.inputs[0])
    # coulures verticales (bruit étiré)
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (9, 9, 0.25)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nc = N.new("ShaderNodeTexNoise"); nc.inputs["Scale"].default_value = 1.0
    L.new(mp.outputs[0], nc.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.55
    mr.inputs["From Max"].default_value = 0.75
    L.new(nc.outputs["Fac"], mr.inputs["Value"])
    mixc = N.new("ShaderNodeMix"); mixc.data_type = 'RGBA'; mixc.blend_type = 'MULTIPLY'
    ins = [s for s in mixc.inputs if s.type == 'RGBA']
    L.new(mr.outputs[0], mixc.inputs[0]); L.new(rp.outputs[0], ins[0])
    ins[1].default_value = (0.30, 0.27, 0.16, 1)
    out_c = [s for s in mixc.outputs if s.type == 'RGBA'][0]
    # frontière carrelage / peinture à 1,15 m
    gt = N.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 1.30 - 1.35  # coordonnées objet : le mur est centré à 1,35 m
    L.new(sep.outputs["Z"], gt.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    ins2 = [s for s in mix.inputs if s.type == 'RGBA']
    L.new(gt.outputs[0], mix.inputs[0]); L.new(br.outputs["Color"], ins2[0]); L.new(out_c, ins2[1])
    L.new([s for s in mix.outputs if s.type == 'RGBA'][0], b.inputs["Base Color"])
    rg = N.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value = 0.18
    rg.inputs["To Max"].default_value = 0.62
    L.new(gt.outputs[0], rg.inputs["Value"]); L.new(rg.outputs[0], b.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
    L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m


def mat_plafond():
    m, nt, b = mat_base("plafond")
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.6; br.inputs["Row Height"].default_value = 0.6
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Color1"].default_value = (0.36, 0.36, 0.30, 1)
    br.inputs["Color2"].default_value = (0.28, 0.28, 0.22, 1)
    br.inputs["Mortar"].default_value = (0.05, 0.05, 0.05, 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.7
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.45; rp.color_ramp.elements[0].color = (0.35, 0.27, 0.12, 1)
    rp.color_ramp.elements[1].position = 0.62; rp.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(nz.outputs["Fac"], rp.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.0
    ins = [s for s in mix.inputs if s.type == 'RGBA']
    L.new(br.outputs["Color"], ins[0]); L.new(rp.outputs[0], ins[1])
    L.new([s for s in mix.outputs if s.type == 'RGBA'][0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    return m


def mat_eau():
    """Eau noire, presque un miroir ; le relief bouge très lentement (W du bruit 4D)."""
    m, nt, b = mat_base("eau")
    N, L = nt.nodes, nt.links
    b.inputs["Base Color"].default_value = (0.004, 0.008, 0.007, 1)
    b.inputs["Roughness"].default_value = 0.035
    b.inputs["IOR"].default_value = 1.33
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 0.35, 1.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'
    nz.inputs["Scale"].default_value = 5.5; nz.inputs["Detail"].default_value = 2.0
    L.new(mp.outputs[0], nz.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.055
    bp.inputs["Distance"].default_value = 0.02
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    nz.inputs["W"].default_value = 0.0
    nz.inputs["W"].keyframe_insert("default_value", frame=1)
    nz.inputs["W"].default_value = 1.6
    nz.inputs["W"].keyframe_insert("default_value", frame=240)
    lineaires(nt)
    return m


def mat_simple(nom, couleur, rug=0.6, metal=0.0):
    m, nt, b = mat_base(nom)
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    return m


def mat_emission(nom, couleur, force):
    m, nt, b = mat_base(nom)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (*couleur, 1)
    b.inputs["Emission Strength"].default_value = force
    return m, b


# ---------- décor ----------
W, H, LG = REG["larg"], REG["haut"], REG["long"]
M_MUR, M_PLAF, M_EAU = mat_mur(), mat_plafond(), mat_eau()
M_SOL = mat_simple("sol", (0.05, 0.06, 0.05), 0.5)
M_PORTE = mat_simple("porte", (0.10, 0.17, 0.17), 0.45)
M_CADRE = mat_simple("cadre", (0.05, 0.05, 0.045), 0.5)
M_VITRE = mat_simple("vitre", (0.01, 0.012, 0.012), 0.08)
M_TOLE = mat_simple("tole", (0.42, 0.43, 0.38), 0.5, 0.3)

Y0 = -4.0  # le couloir continue derrière nous
cy, ly = (Y0 + LG) / 2, LG - Y0
boite("mur_G", (-W / 2 - 0.1, cy, H / 2), (0.2, ly, H), M_MUR)
boite("mur_D", (W / 2 + 0.1, cy, H / 2), (0.2, ly, H), M_MUR)
boite("plafond", (0, cy, H + 0.1), (W + 0.4, ly, 0.2), M_PLAF)
boite("sol", (0, cy, -0.1), (W + 0.4, ly, 0.2), M_SOL)
boite("eau", (0, cy, REG["eau"] - 0.01), (W, ly, 0.02), M_EAU)
boite("mur_dos", (0, Y0 - 0.1, H / 2), (W + 0.4, 0.2, H), M_MUR)
boite("plinthe_G", (-W / 2 + 0.01, cy, 0.06), (0.02, ly, 0.12), M_CADRE)
boite("plinthe_D", (W / 2 - 0.01, cy, 0.06), (0.02, ly, 0.12), M_CADRE)

# mur du fond avec l'ouverture de la porte (0,90 x 2,05, un peu à gauche du centre)
PX, PL, PH = -0.15, 0.90, 2.05
gx0, gx1 = PX - PL / 2, PX + PL / 2
boite("fond_G", ((-W / 2 + gx0) / 2, LG + 0.1, H / 2), (gx0 + W / 2, 0.2, H), M_MUR)
boite("fond_D", ((W / 2 + gx1) / 2, LG + 0.1, H / 2), (W / 2 - gx1, 0.2, H), M_MUR)
boite("fond_H", (PX, LG + 0.1, (H + PH) / 2), (PL, 0.2, H - PH), M_MUR)
for x in (gx0 - 0.03, gx1 + 0.03):
    boite("cadre_fond", (x, LG - 0.01, PH / 2), (0.06, 0.06, PH), M_CADRE)
boite("cadre_fond_h", (PX, LG - 0.01, PH + 0.03), (PL + 0.12, 0.06, 0.06), M_CADRE)

# la pièce derrière la porte : on n'en voit que la lumière
M_CHAUD_MUR = mat_simple("mur_chaud", (0.55, 0.42, 0.28), 0.8)
boite("piece_fond", (PX, LG + 3.2, H / 2), (3.0, 0.2, H), M_CHAUD_MUR)
boite("piece_G", (PX - 1.5, LG + 1.7, H / 2), (0.2, 3.0, H), M_CHAUD_MUR)
boite("piece_D", (PX + 1.5, LG + 1.7, H / 2), (0.2, 3.0, H), M_CHAUD_MUR)
boite("piece_plaf", (PX, LG + 1.7, H + 0.1), (3.2, 3.2, 0.2), M_CHAUD_MUR)
boite("piece_sol", (PX, LG + 1.7, -0.1), (3.2, 3.2, 0.2), M_SOL)
boite("piece_eau", (PX, LG + 1.7, REG["eau"] - 0.01), (3.0, 3.0, 0.02), M_EAU)
m_amp, b_amp = mat_emission("ampoule", REG["chaud"], 220.0)
amp = bpy.data.meshes.new("ampoule"); bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.04); bm.to_mesh(amp); bm.free()
o_amp = bpy.data.objects.new("ampoule", amp); col.objects.link(o_amp)
o_amp.location = (PX + 0.5, LG + 1.9, 2.05); amp.materials.append(m_amp)
boite("fil_ampoule", (PX + 0.5, LG + 1.9, 2.4), (0.006, 0.006, 0.62), M_CADRE)
la = bpy.data.lights.new("lampe_piece", 'POINT'); la.energy = 2600; la.color = REG["chaud"]
la.shadow_soft_size = 0.04
o_la = bpy.data.objects.new("lampe_piece", la); col.objects.link(o_la)
o_la.location = o_amp.location

# le battant : charnière à gauche, entrouvert vers la pièce, se referme à la fin
piv = bpy.data.objects.new("porte_pivot", None); col.objects.link(piv)
piv.location = (gx0, LG + 0.18, 0)
bat = boite("porte_battant", (PL / 2, 0, PH / 2 + 0.02), (PL - 0.01, 0.04, PH - 0.03), M_PORTE)
bat.parent = piv
f0, f1 = REG["porte_ferme"]
piv.rotation_euler = (0, 0, math.radians(52)); piv.keyframe_insert("rotation_euler", frame=1)
piv.keyframe_insert("rotation_euler", frame=f0)
piv.rotation_euler = (0, 0, math.radians(3.0)); piv.keyframe_insert("rotation_euler", frame=f1 - 4)
piv.rotation_euler = (0, 0, 0); piv.keyframe_insert("rotation_euler", frame=f1)
# départ sec, fin amortie : la porte est poussée puis freinée par le groom
cb = anim_utils.action_get_channelbag_for_slot(piv.animation_data.action, piv.animation_data.action_slot)
for fc in cb.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'

# portes des classes : espacements et côtés irréguliers, aucune en face d'une autre
portes = [(-1, 1.2), (1, 4.6), (-1, 9.3), (1, 13.2), (-1, 17.1), (1, 18.6), (-1, 22.9)]
for cote, y in portes:
    x = cote * (W / 2)
    boite("cl_porte", (x - cote * 0.005, y, 1.02), (0.05, 0.86, 2.02), M_PORTE)
    boite("cl_cadre_h", (x - cote * 0.02, y, 2.07), (0.06, 1.0, 0.07), M_CADRE)
    for dy in (-0.465, 0.465):
        boite("cl_cadre", (x - cote * 0.02, y + dy, 1.04), (0.06, 0.07, 2.08), M_CADRE)
    boite("cl_vitre", (x - cote * 0.032, y + 0.18, 1.55), (0.012, 0.22, 0.42), M_VITRE)
    boite("cl_poignee", (x - cote * 0.06, y - 0.33, 1.0), (0.05, 0.11, 0.02), M_TOLE)

# ---------- néons ----------
def cles_neon(extinction, niveau):
    """Niveaux par image. Chaque tube meurt à sa façon (motifs écrits à la main, pas du bruit)."""
    motifs = [
        [(-11, 0.25), (-10, 1.0), (-6, 0.1), (-5, 0.85), (-2, 0.3), (0, 0.0)],
        [(-7, 0.5), (-5, 1.0), (-3, 0.15), (-2, 1.1), (0, 0.0), (4, 0.22), (5, 0.0)],
        [(-14, 0.6), (-13, 1.0), (-9, 0.2), (-8, 1.0), (-4, 0.45), (-3, 0.12), (-1, 0.7), (0, 0.0)],
        [(-3, 0.3), (-2, 1.0), (0, 0.0)],
    ]
    m = rnd.choice(motifs)
    return [(1, niveau)] + [(extinction + d, niveau * v) for d, v in m]


for i, (y, p, ang, ext) in enumerate(REG["neons"], 1):
    x = rnd.uniform(-0.12, 0.12)
    pend = (i == 4)
    piv_n = bpy.data.objects.new(f"neon{i}", None); col.objects.link(piv_n)
    piv_n.location = (x, y, H); piv_n.rotation_euler = (0, 0, math.radians(ang))
    if pend:  # un bout décroché : il pend de 11°
        piv_n.location = (x, y - 0.62, H); piv_n.rotation_euler = (math.radians(-11), 0, math.radians(ang))
    dy = 0.62 if pend else 0.0
    cais = boite(f"neon{i}_caisson", (0, dy, -0.03), (0.16, 1.27, 0.06), M_TOLE); cais.parent = piv_n
    m_t, b_t = mat_emission(f"neon{i}_tube", REG["vert"], 0.0)
    me = bpy.data.meshes.new(f"neon{i}_tube"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.014, radius2=0.014, depth=1.2)
    bm.to_mesh(me); bm.free(); me.materials.append(m_t)
    tube = bpy.data.objects.new(f"neon{i}_tube", me); col.objects.link(tube)
    tube.parent = piv_n; tube.location = (0, dy, -0.078); tube.rotation_euler = (math.radians(90), 0, 0)
    if ext is None:
        b_t.inputs["Base Color"].default_value = (0.25, 0.26, 0.24, 1)
        continue
    ld = bpy.data.lights.new(f"neon{i}_lum", 'AREA'); ld.shape = 'RECTANGLE'
    ld.size, ld.size_y = 0.06, 1.2; ld.color = REG["vert"]
    lo = bpy.data.objects.new(f"neon{i}_lum", ld); col.objects.link(lo)
    lo.parent = piv_n; lo.location = (0, 0, -0.10)
    for f, v in cles_neon(ext, p):
        ld.energy = REG["watts_neon"] * v; ld.keyframe_insert("energy", frame=f)
        b_t.inputs["Emission Strength"].default_value = 28.0 * v
        b_t.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    constantes(ld); constantes(m_t.node_tree)


# ---------- caméras : 3 plans, 3 pieds verrouillés (régime FIXE) ----------
def camera(nom, pos, vise, focale, roulis=0.0):
    cd = bpy.data.cameras.new(nom); cd.lens = focale; cd.sensor_fit = 'AUTO'
    cd.clip_start, cd.clip_end = 0.05, 200
    co = bpy.data.objects.new(nom, cd); col.objects.link(co)
    co.location = pos
    d = Vector(vise) - Vector(pos)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    co.rotation_euler.rotate_axis('Z', math.radians(roulis))
    return co

# Version « fluide » : un seul plan, la caméra glisse dans le couloir à hauteur d'enfant (régime RIG).
# Vitesse constante (on flotte), puis elle freine d'elle-même quand la porte se referme. Aucun tremblé.
c1 = camera("cam_glisse", (0.34, 0.5, 1.12), (-0.15, 26.0, 1.10), 24)
V, F_FREIN, TAU = 1.25, 192, 0.55          # m/s, image où elle commence à freiner, temps de freinage (s)
y, x = 0.5, 0.34
for f in range(1, 241):
    v = V if f < F_FREIN else V * math.exp(-((f - F_FREIN) / 24.0) / TAU)
    y += v / 24.0
    x = 0.34 - 0.22 * min(1.0, f / 200.0)   # elle se recentre lentement sur la porte
    c1.location = (x, y, 1.12)
    c1.keyframe_insert("location", frame=f)
r0 = c1.rotation_euler.copy()
c1.keyframe_insert("rotation_euler", frame=1)
c1.rotation_euler.rotate_axis('Z', math.radians(-1.6))
c1.keyframe_insert("rotation_euler", frame=240)
lineaires(c1)
sc.camera = c1
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5

# ---------- monde et rendu ----------
w = bpy.data.worlds.new("noir"); sc.world = w
if not w.node_tree or not w.node_tree.nodes:
    w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0, 0, 0, 1)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
sc.cycles.sample_clamp_indirect = 4.0
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
sc.view_settings.exposure = 0.5

bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath("//" + SORTIE) if not SORTIE.startswith("/") else SORTIE)
print("OK", SORTIE, len(bpy.data.objects), "objets")
