# CLAUDEMAP

## Projet
Dépôt initial : build Minecraft (`source/`, `.github/workflows/build.yml`).
Ajout : **complément désenfumage IT 246** d'une clinique privée (ERP type U), dans `desenfumage/`.

## Structure `desenfumage/`
- `PLAN_DESENFUMAGE_COMPLET_IT246.dxf` : livrable principal (plan archi propre, réseau BET reporté à l'identique et nouveaux réseaux N1/N2/N3).
- `NOTE_DESENFUMAGE_IT246.md` : note technique (zones, débits, sections, terrasse, points à valider).
- `planches/` : PNG par niveau et PDF de contrôle.
- `scripts/` : chaîne Python (ezdxf) :
  - `fixdxf.py` : répare les MTEXT multi-lignes produits par LibreDWG `dwg2dxf`.
  - `floors.py` : cadres des niveaux, ancrage (centre de la cage du monte-malade), translation BET → archi `T_ARCHI`.
  - `geodb*.py` : base des murs par niveau en coordonnées locales.
  - `shaftcheck.py`, `search.py` : validation et recherche des colonnes montantes sur tous les niveaux.
  - `roofopt.py` : optimisation de la position rejet/prise en terrasse (≥ 8 m).
  - `design.py` : **définition des nouveaux réseaux** (modifier ici).
  - `build.py` : génération du DXF final. `sheets.py` : génération des planches.

## Décisions validées
- Fond de travail = plan archi propre. Réseau BET recopié sans modification.
- Repère local commun = centre de la cage du monte-malade (cage identique à tous les niveaux).
- Nouveaux réseaux : extraction en vert (3), amenée en magenta (6), calques `N-DF-*`.
- Distance mini rejet/prise = 8 m. Les rejets BET non conformes sont marqués « à remonter ».

## État / prochaines étapes
- Fait : SS (parking et hall morgue), ES (couloir nord), colonnes N1/N2/N3, caissons VN1/VN2/VN3.
- À faire selon le retour de l'utilisateur : autres zones à traiter, conversion DWG via AutoCAD, calcul des pertes de charge.

## Outils (environnement)
LibreDWG 0.13.3 compilé dans `/opt/libredwg` (dwg2dxf ; dxf2dwg trop lent sur ce fichier). Python : ezdxf, matplotlib.
