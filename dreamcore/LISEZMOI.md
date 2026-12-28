# « Personne n'a éteint » : animation dark dreamcore (maquette)

Un couloir d'école inondé, la nuit. Les néons meurent un par un, du fond vers nous.
Il ne reste que la porte chaude au bout. Puis quelqu'un la referme.

10 s, 9:16, 24 i/s, 3 plans fixes (pied verrouillé, aucune dérive).

| Plan | Images | Caméra | Ce qui se passe |
|---|---|---|---|
| 1 | 1-100 | au ras de l'eau, 22 mm | trois néons s'éteignent du fond vers nous (17, 44, 78) ; la porte chaude apparaît au bout |
| 2 | 101-156 | surveillance en plongée, 18 mm, penchée de 4° | le néon au-dessus de l'eau grésille et meurt (135), puis celui derrière nous (151) : noir, sauf la porte |
| 3 | 157-240 | basse, 40 mm, vers la porte | la porte et son reflet ; elle se referme (204-226) ; noir |

## Fichiers
- `couloir_build.py` : construit toute la scène (réglages dans `REG` : néons, images d'extinction, couleurs, porte) et enregistre le .blend.
- `rendre.py` : rend des images ; la caméra suit les marqueurs de la timeline.
- `finition_maquette.py` : grain, halo et noirs verdis provisoires (à refaire dans After Effects).
- `couloir.blend` : la scène prête à ouvrir (Blender 5.2).
- `maquette.mp4` : la maquette (360×640 agrandie, 12 i/s, 16 échantillons).

## Rendu propre sur le PC
```
blender -b couloir.blend -P rendre.py -- --gpu --larg 1080 --ech 64 --debut 1 --fin 240 --dossier rendu
```
Cycles en CUDA (les reflets dans l'eau en ont besoin).

## Ce qui manque
- Le son : bourdonnement des néons, grésillement à chaque extinction, gouttes, la porte qui claque (vrais SFX, banque horreur).
- La finition dans After Effects (grain, halo, look VHS).
- Le décor est fait de boîtes par script : portes, poignées et néons sont à remplacer par de vrais modèles si l'idée est gardée.
