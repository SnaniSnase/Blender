# « Personne n'a éteint » : animation dark dreamcore (maquette)

Un couloir d'école inondé, la nuit. Les néons meurent un par un, du fond vers nous.
Il ne reste que la porte chaude au bout. Puis quelqu'un la referme.

10 s, 9:16, 24 i/s.

## Version fluide (celle du .blend et de `couloir_build.py`)
Un seul plan, sans coupe : la caméra glisse dans le couloir à hauteur d'enfant (1,12 m, 24 mm, 1,25 m/s),
vers la porte chaude. Les néons meurent du fond vers nous (images 20, 52, 122), puis ceux derrière nous (150, 176).
La porte se referme (196-219) et la caméra freine toute seule. Noir.
Vidéo : `maquette_fluide.mp4` (360×640 agrandie, 24 i/s) ; planche : `planche_fluide.png`.

## Première version (3 plans fixes)
`maquette.mp4` et `planche.png` (12 i/s). Son script est dans l'historique git (commit « maquette animée »).

## Fichiers
- `couloir_build.py` : construit toute la scène (réglages dans `REG` : néons, images d'extinction, couleurs, porte) et enregistre le .blend.
- `rendre.py` : rend des images ; la caméra suit les marqueurs de la timeline.
- `finition_maquette.py` : grain, halo et noirs verdis provisoires (à refaire dans After Effects).
- `couloir.blend` : la scène prête à ouvrir (Blender 5.2).

## Rendu propre sur le PC
```
blender -b couloir.blend -P rendre.py -- --gpu --larg 1080 --ech 64 --debut 1 --fin 240 --dossier rendu
```
Cycles en CUDA (les reflets dans l'eau en ont besoin).

## Ce qui manque
- Le son : bourdonnement des néons, grésillement à chaque extinction, gouttes, la porte qui claque (vrais SFX, banque horreur).
- La finition dans After Effects (grain, halo, look VHS).
- Le décor est fait de boîtes par script : portes, poignées et néons sont à remplacer par de vrais modèles si l'idée est gardée.
