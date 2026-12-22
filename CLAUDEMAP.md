# CLAUDEMAP

## Projet
Dépôt initial : build Minecraft (`source/`, `.github/workflows/build.yml`).
Dossier `desenfumage/` : désenfumage IT 246 d'une clinique privée (ERP type U), **indice C du 22-12-2026**.

## Livrables `desenfumage/`
- `PLAN_DESENFUMAGE_AUZIA_INDICE_C.dwg` : plan, format DWG 2000, 12 planches A1 au 1/50 dans l'espace objet (DES-01 à DES-12).
- `PLAN_DESENFUMAGE_AUZIA_INDICE_C_DXF2004.dxf` : secours, même contenu. L'utilisateur a déjà ouvert un DXF 2004 ; son logiciel de CAO n'est pas connu.
- `planches/` : PDF A1 vectoriel et PNG, rendus depuis le DWG relu.
- `NOTE_DE_CALCUL_DESENFUMAGE_INDICE_C.docx` : calculs, annexe A (pertes de charge), annexe B (registre des 83 alertes).
- `DESCRIPTIF_DESENFUMAGE_INDICE_C.docx` : travaux, métré, essais.
- `SIMULATION_DESENFUMAGE_AUZIA_INDICE_C.html` : verdict par zone, fumée visible jusqu'aux bouches.

## Chaîne de calcul `desenfumage/scripts/v2/`
**`conception.py` est la source unique** : débits, sections, positions, zones, portes. Ne rien modifier ailleurs.
| Script | Rôle |
|---|---|
| `smacna.py`, `reseaux.py` | Tracé des gaines (coudes, aubes, transformations) et primitives par niveau |
| `calcul.py` | Vitesses, pertes de charge, ventilateurs, croisements, distances en terrasse |
| `portes.py` | Relevé des portes et des locaux ouverts au public |
| `sections.py`, `sim_data.py`, `sim_controle.js`, `sim_fumee.js`, `maj_simulation.py` | Simulation corrigée à partir du HTML d'origine |
| `mesure.js`, `camp.js`, `up.js`, `alertes.js` | Mesures, essais d'incendie, verdicts, alertes d'origine (Playwright) |
| `fond.py`, `plan.py` | Fond d'architecte nettoyé, puis DXF complet |
| `dxf2dwg/` | DXF vers DWG natif (ACadSharp 3.8.67, .NET 8) |
| `planches.py`, `coherence.py` | Rendu PDF/PNG ; comparaison plan, simulation, note |
| `donnees_docs.py`, `docs.js` | Note de calcul et descriptif Word |
| `floors.py`, `myrender.py`, `fixdxf.py` | Ancrages des niveaux, lecture des calques, réparation des DXF issus de LibreDWG |

Ordre : `fond` → `sections` → `mesure`, `camp` → `maj_simulation` → `up`, `alertes` → `plan` → `dxf2dwg AC1015` → `planches`, `donnees_docs`, `docs`, `coherence`.
Entrées attendues hors dépôt : `/tmp/work/archi.dxf` (plan d'architecte converti par `dwg2dxf` puis `fixdxf.py`), `/tmp/sim/src/orig.html` (simulation fournie), `/tmp/scripts/` (copie de `floors.py` et `myrender.py`).

## Décisions validées
- Repère commun : centre de la cage du monte-malade. Unité : mètre.
- Couleurs : rouge / bleu = réseau BET conservé ; vert / magenta = ajouté ou modifié. Calques `DF-*` et `ARCHI-*`.
- Débit : 1 800 m³/h utiles par UP, × 1,20 au ventilateur ; air neuf 0,55 à 0,65. Air neuf jugé sur 80 % de la section, < 5 m/s. Gaines ≤ 9 m/s.
- Rejet / prise d'air simultanés : 8 m au moins (obtenu 8,6 m).
- SMACNA pour le dessin seulement ; conventions tirées de sources secondaires, la norme n'a pas été consultée.
- N et P remplacent les colonnes N1, N2, N3 de l'indice B, qui traversaient des cages d'escalier.
- **DWG en format 2000 (AC1015)** : les versions 2004 et suivantes écrites par ACadSharp montrent un CRC faux et des sections manquantes dans LibreDWG. Le DWG écrit par LibreDWG (indice B) ne s'ouvrait pas chez l'utilisateur.

## Contrôles passés
- DWG relu par ACadSharp, LibreDWG, GDAL (45 465 entités partout) et ouvert par Aspose ; rendu identique à la source. Pas d'essai dans un logiciel de CAO.
- Plan, simulation et note : 61 bouches et 14 ventilateurs identiques.
- 20 zones : 0 non-conformité, 10 conformes, 10 sous réserve de cloisonnement. ΔP calculée ≤ 71 Pa.

## À faire valider (hors étude)
- Architecte : cloisons R1 à R3, porte R4, portes de recoupement ES et E1, ouvrants de façade E1 et E5.
- Bureau de contrôle : air mécanique de l'escalier 3, variation de vitesse des ventilateurs.
- Structure : trémies N, P, D, I, J, C, E. Fabricants : surfaces libres. Réception : débits, vitesses, ΔP.
- Les documents du 20-12 cités par la simulation n'ont pas été fournis : la note et le descriptif ont été réécrits.
