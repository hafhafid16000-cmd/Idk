# CLAUDEMAP

## Projet
Dépôt initial : build Minecraft (`source/`, `.github/workflows/build.yml`).
Ajout : **complément désenfumage IT 246** d'une clinique privée (ERP type U), dans `desenfumage/`.

## Structure `desenfumage/`
- `PLAN_DESENFUMAGE_COMPLET_IT246.dwg` : livrable DWG R2000 aplati (blocs explosés), validé par relecture (0 erreur, 204 045 entités).
- `PLAN_DESENFUMAGE_COMPLET_IT246.dxf` : livrable le plus fidèle (DXF 2018, blocs, cotes et hachures d'origine) ; plan archi propre, réseau BET à l'identique, nouveaux réseaux N1/N2/N3 et VE-E1.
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
  - `aeraulique.py` : pertes de charge (λ 0,02, fuites +20 %, marge 10 %).
  - Chaîne DWG : `flatten.py` (DXF → DXF R2000 aplati), puis `dxf2mk.py` (→ instructions, textes en cp1252), puis `mkdwg.c` (API LibreDWG → DWG).
  - `libredwg-0.13.3-perf-handles.patch` : trois correctifs LibreDWG.
    - `in_dxf.c` : strlen O(n²).
    - `dwg.c` : index de hachage dans dwg_add_handleref, auparavant O(n²).
    - `bits.c` : le lecteur tronquait les handles à 16 bits.

## Décisions validées
- Fond de travail = plan archi propre. Réseau BET recopié sans modification.
- Repère local commun = centre de la cage du monte-malade (cage identique à tous les niveaux).
- Nouveaux réseaux : extraction en vert (3), amenée en magenta (6), calques `N-DF-*`.
- Distance mini rejet/prise = 8 m. Les rejets BET non conformes sont marqués « à remonter ».
- La façade nord de l'ES est hors sol : les grilles sont maintenues. Le groupe électrogène est traité dans le volume du parking.
- Zone E1 nord-ouest ajoutée. Le volet VE-E1 est placé dans le couloir (et non dans le secrétariat), le piquage est longé sous le mur.
- Sections : N2 en 500×300. Caissons : VN1 300 Pa à variateur, VN3 200 Pa, VN2 250 Pa.

## État / prochaines étapes
- Fait :
  - SS (parking, hall morgue), ES (couloir nord), E1 (couloir nord-ouest).
  - Colonnes N1/N2/N3 et caissons VN1/VN2/VN3.
  - Calcul aéraulique, DWG validé, note et planches.
- DWG généré par LibreDWG : l'utilisateur ne parvient pas à l'ouvrir (logiciel et message d'erreur inconnus). Fourni à la place : `PLAN_DESENFUMAGE_COMPLET_IT246_DXF2004.dxf`, à ouvrir puis enregistrer en DWG. Aspose.CAD écarté (filigrane d'évaluation).
- Ouvert : push GitHub bloqué (accès de l'app Claude au dépôt). Retours du BET/MOE (cf. note § 7).
- Régénération : `build.py`, puis `sheets.py`, puis `flatten.py` → `dxf2mk.py` → `mkdwg`.

## Outils (environnement)
LibreDWG 0.13.3 compilé dans `/opt/libredwg`, avec le patch appliqué. `dxf2dwg` reste inutilisable sur ce fichier (lecteur DXF trop strict, collisions de handles) : utiliser `mkdwg`. Python : ezdxf, matplotlib.
