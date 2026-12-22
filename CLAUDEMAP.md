# CLAUDEMAP

## Projet
Dépôt initial : build Minecraft (`source/`, `.github/workflows/build.yml`).
Dossier `desenfumage/` : désenfumage IT 246 d'une clinique privée (ERP type U), **indice C du 22-12-2026**.

## Livrables `desenfumage/`
- `PLAN_DESENFUMAGE_AUZIA_INDICE_C_AutoCAD2018.dwg` : plan principal (AC1032), 12 planches A1 au 1/50 dans l'espace objet (DES-01 à DES-12).
- `PLAN_DESENFUMAGE_AUZIA_INDICE_C_AutoCAD2004.dwg` : même plan pour un logiciel plus ancien.
- `PLAN_DESENFUMAGE_AUZIA_INDICE_C_DXF2004.dxf` : secours, même contenu. L'utilisateur a déjà ouvert un DXF 2004. Ses deux DWG ont été enregistrés par AutoCAD MEP 2026.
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
| `dxf2dwg.sh` | DXF vers DWG par ODA File Converter 27.11 (www.opendesign.com, à autoriser dans le réseau de l'environnement) |
| `planches.py`, `coherence.py` | Rendu PDF/PNG ; comparaison plan, simulation, note |
| `donnees_docs.py`, `docs.js` | Note de calcul et descriptif Word |
| `floors.py`, `myrender.py`, `fixdxf.py` | Ancrages des niveaux, lecture des calques, réparation des DXF issus de LibreDWG |

Ordre : `fond` → `sections` → `mesure`, `camp` → `maj_simulation` → `up`, `alertes` → `plan` → `dxf2dwg.sh` (ACAD2018 et ACAD2004) → `planches`, `donnees_docs`, `docs`, `coherence`.
Entrées attendues hors dépôt : `/tmp/work/archi.dxf` (plan d'architecte converti par `dwg2dxf` puis `fixdxf.py`), `/tmp/sim/src/orig.html` (simulation fournie), `/tmp/scripts/` (copie de `floors.py` et `myrender.py`).

## Décisions validées
- Repère commun : centre de la cage du monte-malade. Unité : mètre.
- Couleurs : rouge / bleu = réseau BET conservé ; vert / magenta = ajouté ou modifié. Calques `DF-*` et `ARCHI-*`.
- Débit : 1 800 m³/h utiles par UP, × 1,20 au ventilateur ; air neuf 0,55 à 0,65. Air neuf jugé sur 80 % de la section, < 5 m/s. Gaines ≤ 9 m/s.
- Rejet / prise d'air simultanés : 8 m au moins (obtenu 8,6 m).
- SMACNA pour le dessin seulement ; conventions tirées de sources secondaires, la norme n'a pas été consultée.
- N et P remplacent les colonnes N1, N2, N3 de l'indice B, qui traversaient des cages d'escalier.
- **DWG écrit par ODA, au format 2018 comme les DWG de l'utilisateur.** Ne plus livrer de DWG écrit par LibreDWG (16-12) ni par ACadSharp (1er envoi du 22-12) : l'utilisateur n'a pu ouvrir ni l'un ni l'autre.
- Pièges : l'alerte CRC de LibreDWG apparaît aussi sur les DWG d'AutoCAD, elle ne prouve rien ; l'audit ODA accepte le DWG du 16-12 qui ne s'ouvrait pas, il ne suffit pas non plus. Seul l'essai de l'utilisateur fait foi : garder `dxf2dwg.sh` en ACAD2018 pour les prochains plans.
- Limites du dessin (`$EXTMIN`, `$EXTMAX`) à écrire dans `plan.py`, sinon l'en-tête contient 1e20.

## Contrôles passés
- DWG 2018 et 2004 relus par ODA, ACadSharp et LibreDWG : 45 465 entités, 43 calques, écart de position des polylignes < 1e-9 m, rendu des 12 planches identique à la source. **Ouverture du DWG 2018 confirmée par l'utilisateur le 22-12-2026** ; DWG 2004 non essayé.
- Plan, simulation et note : 61 bouches et 14 ventilateurs identiques.
- 20 zones : 0 non-conformité, 10 conformes, 10 sous réserve de cloisonnement. ΔP calculée ≤ 71 Pa.

## À faire valider (hors étude)
- Architecte : cloisons R1 à R3, porte R4, portes de recoupement ES et E1, ouvrants de façade E1 et E5.
- Bureau de contrôle : air mécanique de l'escalier 3, variation de vitesse des ventilateurs.
- Structure : trémies N, P, D, I, J, C, E. Fabricants : surfaces libres. Réception : débits, vitesses, ΔP.
- Les documents du 20-12 cités par la simulation n'ont pas été fournis : la note et le descriptif ont été réécrits.
