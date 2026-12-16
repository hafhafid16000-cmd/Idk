# Complément désenfumage – Clinique privée (ERP type U) – IT 246

**Fond de plan :** `CLINIQUE_MINISTRE_07-10-26_dernier_plan_archi.dwg` (plan propre).
**Réseau BET** (`PLANS_DESENFUMAGE_11112026.dwg`) : reporté **à l'identique** (mêmes sections, mêmes superpositions), calques `A-EDF`, `A-SDF`, `A-EDF-fin`, `A-SDF-fin`, `couper`.
Recalage BET → plan propre : translation **(+3,8688 ; +516,8947) m**, vérifiée sur 3 121 segments de murs identiques.

## 1. Fichiers
| Fichier | Contenu |
|---|---|
| `PLAN_DESENFUMAGE_COMPLET_IT246.dwg` | **Plan de travail DWG (AutoCAD 2000, ouvrable par toutes les versions)**. Géométrie « explosée » (blocs, cotes, splines → lignes/arcs/polylignes), calques, couleurs, épaisseurs et textes conservés ; hachures pleines réduites à leurs contours |
| `PLAN_DESENFUMAGE_COMPLET_IT246.dxf` | Même plan en DXF AutoCAD 2018 **avec blocs, cotes et hachures d'origine** (version la plus fidèle) |
| `planches/01…10_*.png`, `PLANCHES_DESENFUMAGE.pdf` | Planches de contrôle par niveau (SS → terrasse) |
| `scripts/` | Chaîne de calcul reproductible (recalage, contrôle des gaines, optimisation terrasse, génération DXF) |

## 2. Calques ajoutés
| Calque | Couleur | Objet |
|---|---|---|
| `N-DF-EXT-*` (GAINES, COLONNES, VOLETS, CERCLES, VENTILATEURS, TEXTES) | 3 vert | Nouveaux réseaux **d'extraction** |
| `N-DF-AMN-*` | 6 magenta | Nouveaux réseaux **d'amenée d'air** |
| `N-DF-REMONTEE` | 1 rouge | Rejets BET existants **à remonter** + cercle 8 m |
| `N-DF-CONTROLE-8M` | 8 gris | Cercles de contrôle 8 m des autres rejets existants |
| `N-DF-PRISES-EXIST` | 4 cyan | Repérage des prises d'air existantes en terrasse |
| `N-DF-CARTOUCHE` | 2 jaune | Légende |

**Murs :** calques murs/poteaux passés en couleur 7, épaisseur 0,50 mm ; mobilier, hachures, équipements et véhicules en gris 253 (0,13 mm) pour travailler sur les murs.

## 3. Zones non traitées par le BET et traitées ici
Repère : cantons BET = contours `couper` + volets existants. Les étages courants (RDC → 6e) sont couverts par le BET.

| Niveau | Zone | Exigence IT 246 | Solution |
|---|---|---|---|
| SS (−7,48) | Parking + groupe électrogène ≈ 360 m² | Local > 100 m² en sous-sol | Extraction mécanique 1 m³/s/100 m² → **3,6 m³/s = 12 960 m³/h**, 2 bouches (≤ 320 m²/bouche) VP1/VP2 600×800. Amenée naturelle par la rampe d'accès |
| SS | Hall morgue / attente famille | Circulation encloisonnée | Extraction 0,5 m³/s/UP × 3 UP = **5 400 m³/h** (VH1, partie haute) ; amenée ≈ 0,6 × Qe = **3 240 m³/h** (VH2, partie basse) |
| ES (−4,08) | Couloir nord (scanner → radiologie, ≈ 16 m) | Circulation encloisonnée | Extraction **5 400 m³/h** (VE1, VE2 en plafond) ; amenée naturelle **3 240 m³/h** par conduit 600×400 vers grille en façade nord (VA1, partie basse) |
| 1er étage | Couloir nord-ouest (x −10,8…−8,6 ; y 10…16) + dégagement secrétariat, en cul-de-sac au-delà du volet BET colonne A | Circulation encloisonnée, partie non couverte par le canton BET | Volet d'étage **VE-E1 400×800** en plafond **dans le couloir** (jonction), **3 600 m³/h**, piquage 500×400 sur N1 longé sous le mur haut du secrétariat ; ouvert avec le canton BET colonne A (l'amenée du canton BET sert aux deux) |

Alternance des bouches : VE1 → VA1 = 6,7 m ; VA1 → VE2 = 3,3 m (≤ 10 m en ligne droite) ; extrémités de couloir à 1,1 m et 4,9 m des bouches.

## 4. Colonnes montantes (contrôle automatique sur les 10 niveaux)
Chaque colonne est vérifiée : aucun mur traversé, plaquée contre un mur (façade nord) à chaque niveau, aucune interférence avec les gaines BET (marge 0,15 m). Aucune colonne ne tombe au centre d'un local.

| Colonne | Fonction | Gaine | Conduit | Q (m³/h) | V (m/s) | Niveaux |
|---|---|---|---|---|---|---|
| N1 | Extraction SS parking / SS hall / couloir NO E1 (un canton à la fois) | 1,20 × 0,70 | 1000×500 | 12 960 max | 7,2 | SS → terrasse |
| N2 | Amenée SS hall | 0,70 × 0,50 | **500×300** | 3 240 | 6,0 | SS → ES (caisson VN2 + prise en façade nord) |
| N3 | Extraction couloir nord ES | 0,70 × 0,50 | 600×400 | 5 400 | 6,3 | ES → terrasse |

Les branches : parking 700×400 (6 480 m³/h, 6,4 m/s), hall 600×400 (5 400 m³/h, 6,3 m/s).
Les traversées de zones hors canton desservi sont à réaliser en **conduit résistant au feu EI 60 (S)**, à confirmer selon le classement du bâtiment.

## 5. Terrasse – ventilateurs et non-croisement des flux
Critère appliqué : **distance ≥ 8 m** entre tout rejet de fumées et toute prise d'air neuf (règle de l'art / prescriptions de projet NF S 61-937 ; valeur non confirmée dans le texte de l'IT 246).

| Nouveau caisson | Position | Q | Prise d'air la plus proche |
|---|---|---|---|
| VN1 – F400-120 à variateur | NO terrasse +24,99 (à l'est de l'édicule) | 12 960 m³/h | 8,2 m (P-BET1) ✔ |
| VN3 – F400-120 | NE terrasse, sur N3 | 5 400 m³/h | 11,9 m (P-BET2) ✔ |
| VN2 – amenée (alimentation secourue) | Niveau ES, prise en façade nord | 3 240 m³/h | > 25 m de tout rejet (dénivelé) ✔ |

### Calcul aéraulique (`scripts/aeraulique.py`)
Hypothèses : λ = 0,02, ρ = 1,2 kg/m³, fuites des conduits +20 % (Q ventilateur = 1,2 × Q nominal), singularités par ζ (coudes 0,3, volets 1,0, grilles 1,5, rejet 1,0), marge 10 %.

| Caisson | Cas dimensionnant | Q nominal | Q ventilateur | ΔP calculée | ΔP retenue |
|---|---|---|---|---|---|
| VN1 | Parking SS | 12 960 | 15 550 m³/h | 260 Pa | **300 Pa** (hall : 120 Pa, couloir E1 : ≈ 65 Pa → variateur ou registre de réglage par canton) |
| VN3 | Couloir nord ES | 5 400 | 6 480 m³/h | 150 Pa | **200 Pa** |
| VN2 | Amenée hall SS | 3 240 | 3 890 m³/h | 215 Pa | **250 Pa** (conduit porté à 500×300 : V = 6,0 m/s au lieu de 7,5 m/s) |
| Amenée naturelle ES | — | 3 240 | — | ≈ 33 Pa à 3,75 m/s | ✔ (< 5 m/s) |

**Rejets BET existants à moins de 8 m d'une prise d'air → à remonter** (rejet vertical rehaussé ≥ 2,00 m au-dessus de la prise la plus proche, ou déplacement) :
- R-BET1 (caisson DF 10 800 m³/h) : 7,4 m de P-BET1
- R-BET6 (caisson DF F400 8 640 m³/h) : 6,7 m de P-BET1 et 6,0 m de P-BET3
- R-BET7 (caisson DF F400 8 640 m³/h, terrasse +14,62) : 6,3 m de P-BET3

Positions des caissons BET relevées sur le dessin (±0,3 m).

## 6. Décisions prises (points précédemment ouverts)
1. **Façade nord ES hors sol** : confirmé sur la façade latérale et les coupes du plan archi (baies et impostes au niveau ES). Les grilles de prise d'air et d'amenée naturelle en façade nord sont maintenues.
2. **Groupe électrogène** : il n'est pas encloisonné au plan. Il est donc traité dans le volume désenfumé du parking. S'il est encloisonné plus tard, son local aura besoin de sa propre ventilation, à traiter à part.
3. **Zones complémentaires** : les étages courants ont été recontrôlés. Une seule zone non couverte a été trouvée : le **couloir nord-ouest du 1er étage**, traité par VE-E1. Au 4e étage, le couloir nord est déjà couvert par les bouches BET E et I.
4. **Pertes de charge** : calculées (§ 5), elles remplacent les estimations.
5. **DWG** : fourni (`PLAN_DESENFUMAGE_COMPLET_IT246.dwg`).
   - Il a été généré avec LibreDWG, sur lequel trois correctifs ont été appliqués : `scripts/libredwg-0.13.3-perf-handles.patch` et `scripts/mkdwg.c`.
   - Contrôle par relecture DWG → DXF : 0 erreur, 204 045 entités, contenu identique calque par calque au plan aplati.
   - Le fichier n'a pas pu être ouvert dans AutoCAD dans cet environnement. À la première ouverture, lancer la commande `AUDIT`.

## 7. Reste à la charge du BET / MOE
- Classement des conduits (EI 60 S) et des volets, selon le classement final du bâtiment.
- Asservissements SSI : une seule zone ouverte à la fois sur N1, et ouverture de VE-E1 avec le canton A.
- Vérification structurelle des trémies de N1, N2 et N3, et des supports des caissons en terrasse.
