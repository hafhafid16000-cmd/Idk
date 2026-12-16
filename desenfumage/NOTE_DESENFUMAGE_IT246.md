# Complément désenfumage – Clinique privée (ERP type U) – IT 246

**Fond de plan :** `CLINIQUE_MINISTRE_07-10-26_dernier_plan_archi.dwg` (plan propre).
**Réseau BET** (`PLANS_DESENFUMAGE_11112026.dwg`) : reporté **à l'identique** (mêmes sections, mêmes superpositions), calques `A-EDF`, `A-SDF`, `A-EDF-fin`, `A-SDF-fin`, `couper`.
Recalage BET → plan propre : translation **(+3,8688 ; +516,8947) m**, vérifiée sur 3 121 segments de murs identiques.

## 1. Fichiers
| Fichier | Contenu |
|---|---|
| `PLAN_DESENFUMAGE_COMPLET_IT246.dxf` | Plan de travail complet (AutoCAD 2018). Ouvrir puis *Enregistrer sous* `.dwg` |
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

Alternance des bouches : VE1 → VA1 = 6,7 m ; VA1 → VE2 = 3,3 m (≤ 10 m en ligne droite) ; extrémités de couloir à 1,1 m et 4,9 m des bouches.

## 4. Colonnes montantes (contrôle automatique sur les 10 niveaux)
Chaque colonne est vérifiée : aucun mur traversé, plaquée contre un mur (façade nord) à chaque niveau, aucune interférence avec les gaines BET (marge 0,15 m). Aucune colonne ne tombe au centre d'un local.

| Colonne | Fonction | Gaine | Conduit | Q (m³/h) | V (m/s) | Niveaux |
|---|---|---|---|---|---|---|
| N1 | Extraction SS (parking + hall) | 1,20 × 0,70 | 1000×500 | 12 960 | 7,2 | SS → terrasse |
| N2 | Amenée SS hall | 0,70 × 0,50 | 400×300 | 3 240 | 7,5 | SS → ES (caisson VN2 + prise en façade nord) |
| N3 | Extraction couloir nord ES | 0,70 × 0,50 | 600×400 | 5 400 | 6,3 | ES → terrasse |

Les branches : parking 700×400 (6 480 m³/h, 6,4 m/s), hall 600×400 (5 400 m³/h, 6,3 m/s).
Les traversées de zones hors canton desservi sont à réaliser en **conduit résistant au feu EI 60 (S)**, à confirmer selon le classement du bâtiment.

## 5. Terrasse – ventilateurs et non-croisement des flux
Critère appliqué : **distance ≥ 8 m** entre tout rejet de fumées et toute prise d'air neuf (règle de l'art / prescriptions de projet NF S 61-937 ; valeur non confirmée dans le texte de l'IT 246).

| Nouveau caisson | Position | Q | Prise d'air la plus proche |
|---|---|---|---|
| VN1 – F400-120 | NO terrasse +24,99 (à l'est de l'édicule) | 12 960 m³/h | 8,2 m (P-BET1) ✔ |
| VN3 – F400-120 | NE terrasse, sur N3 | 5 400 m³/h | 11,9 m (P-BET2) ✔ |
| VN2 – amenée | Niveau ES, prise en façade nord | 3 240 m³/h | > 25 m de tout rejet (dénivelé) ✔ |

**Rejets BET existants à moins de 8 m d'une prise d'air → à remonter** (rejet vertical rehaussé ≥ 2,00 m au-dessus de la prise la plus proche, ou déplacement) :
- R-BET1 (caisson DF 10 800 m³/h) : 7,4 m de P-BET1
- R-BET6 (caisson DF F400 8 640 m³/h) : 6,7 m de P-BET1 et 6,0 m de P-BET3
- R-BET7 (caisson DF F400 8 640 m³/h, terrasse +14,62) : 6,3 m de P-BET3

Positions des caissons BET relevées sur le dessin (±0,3 m).

## 6. Points à valider
1. **Périmètre :** les zones ajoutées viennent de mon analyse des cantons BET. Indiquer toute autre zone que vous considérez comme non traitée.
2. **Façade nord ES :** les grilles de prise d'air et d'amenée naturelle supposent que la façade nord de l'ES est hors sol (impostes présentes au plan). À vérifier sur coupe.
3. **Salle scanner (ES) :** aucun conduit nouveau ne la traverse. N3 et l'amenée passent par le vestiaire et le local technique.
4. **Groupe électrogène :** il est inclus dans le volume du parking. S'il est encloisonné, son désenfumage ou sa ventilation propre est à traiter à part.
5. **Pertes de charge :** les valeurs des caissons sont estimées (350 à 450 Pa) et sont à confirmer par le calcul aéraulique du BET.
6. **DWG :** le DXF est au format AutoCAD 2018. Pour obtenir le `.dwg`, ouvrir le DXF dans AutoCAD puis *Enregistrer sous*. La conversion automatique n'a pas abouti dans cet environnement.
