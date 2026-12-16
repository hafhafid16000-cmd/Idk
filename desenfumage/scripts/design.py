# -*- coding: utf-8 -*-
"""Definition des nouveaux reseaux de desenfumage (coordonnees LOCALES, origine = centre cage monte-malade, m)."""
# ---- colonnes montantes (rectangles x0,y0,x1,y1) ----
N1 = dict(id='N1', type='EXT', rect=(-7.5,18.05,-6.3,18.75), levels=['SS','ES','RDC','E1','E2','E3','E4','E5','E6','TOIT'],
          txt="COLONNE N1 - EXTRACTION DF 1000x500\nQ=12960 m3/h - conduit EI 60 (S)\nREMONTEE SS -> TERRASSE")
N2 = dict(id='N2', type='AMN', rect=(-8.9,18.25,-8.2,18.75), levels=['SS','ES'],
          txt="COLONNE N2 - AMENEE D'AIR 400x300\nQ=3240 m3/h - conduit EI 60\nREMONTEE SS -> ES (prise facade nord)")
N3 = dict(id='N3', type='EXT', rect=(8.85,18.25,9.55,18.75), levels=['ES','RDC','E1','E2','E3','E4','E5','E6','TOIT'],
          txt="COLONNE N3 - EXTRACTION DF 600x400\nQ=5400 m3/h - conduit EI 60 (S)\nREMONTEE ES -> TERRASSE")
SHAFTS=[N1,N2,N3]

# ---- reseaux horizontaux : (niveau, type, largeur plan m, polyligne, libelle) ----
DUCTS = [
 # SS : parking (local > 100 m2 en sous-sol) + hall morgue (circulation)
 ('SS','EXT',1.00,[(-6.9,18.05),(-6.9,10.2),(4.2,10.2),(4.2,7.9)],"EXT 1000x500 Q=12960 m3/h V=7.2 m/s"),
 ('SS','EXT',0.60,[(0.6,10.2),(0.6,3.2)],"EXT 600x400 Q=5400 m3/h V=6.3 m/s"),
 ('SS','AMN',0.40,[(-8.55,18.25),(-8.55,6.6),(-0.4,6.6),(-0.4,-0.6)],"AMN 400x300 Q=3240 m3/h V=7.5 m/s"),
 # ES : couloir nord (circulation non traitee)
 ('ES','EXT',0.60,[(9.2,18.25),(9.2,14.65),(-4.2,14.65)],"EXT 600x400 Q=5400 m3/h V=6.3 m/s"),
 ('ES','AMN',0.60,[(2.9,18.85),(2.9,15.3)],"AMN NATURELLE 600x400 Q=3240 m3/h V=3.8 m/s"),
 ('ES','AMN',0.40,[(-10.2,18.5),(-8.9,18.5)],"AMN 400x300 (caisson -> N2)"),
 # TERRASSE
 ('TOIT','EXT',0.50,[(-7.5,18.4),(-9.4,18.4)],"EXT 1000x500 (pose sur chant)"),
 ('TOIT','EXT',0.60,[(9.2,18.25),(9.2,18.0)],""),
]
# ---- bouches / volets : (niveau, type, x, y, libelle) ----
VOLETS = [
 ('SS','EXT',-6.9,13.5,"VP1 - Volet DF 600x800 (parking)\nQ=6480 m3/h - grille haute"),
 ('SS','EXT', 4.2, 8.3,"VP2 - Volet DF 600x800 (parking)\nQ=6480 m3/h - grille haute"),
 ('SS','EXT', 0.6, 3.3,"VH1 - Volet DF 400x800 (hall morgue)\nQ=5400 m3/h - partie haute"),
 ('SS','AMN',-0.4,-0.6,"VH2 - Volet amenee 400x800 (hall morgue)\nQ=3240 m3/h - partie basse"),
 ('ES','EXT',-3.8,14.65,"VE1 - Volet DF 400x800 (couloir nord)\nQ=2700 m3/h - plafond"),
 ('ES','EXT', 6.2,14.65,"VE2 - Volet DF 400x800 (couloir nord)\nQ=2700 m3/h - plafond"),
 ('ES','AMN', 2.9,15.25,"VA1 - Volet amenee 400x800 (couloir nord)\nQ=3240 m3/h - partie basse"),
]
# ---- equipements terrasse / prise facade ----
FANS = [
 dict(level='TOIT', type='EXT', c=(-10.1,18.0), s=1.4, txt="VN1 - Caisson de desenfumage F400-120\nQ=12960 m3/h - Pdc=450 Pa\nRejet vertical - rayon 8 m"),
 dict(level='TOIT', type='EXT', c=(9.2,17.4), s=1.2, txt="VN3 - Caisson de desenfumage F400-120\nQ=5400 m3/h - Pdc=400 Pa\nRejet vertical - rayon 8 m"),
 dict(level='ES', type='AMN', c=(-10.9,18.1), s=1.0, txt="VN2 - Caisson d'amenee d'air neuf\nQ=3240 m3/h - Pdc=350 Pa\nPrise d'air facade nord (grille 600x400)"),
]
FACADE_GRILLES = [('ES',-10.9,18.9,"Grille prise d'air facade 600x400"),('ES',2.9,18.9,"Grille amenee naturelle facade 600x400")]
# ---- terrasse : rejets / prises existants BET (centres caissons, releves) ----
EXIST_PRISES = {'P-BET1':(-4.6,11.9),'P-BET2':(0.2,9.6),'P-BET3':(-14.8,10.5),'P-BET4':(-9.2,-3.7),'P-BET5':(2.9,-2.2)}
EXIST_REJETS = {'R-BET1':(-0.8,18.2),'R-BET2':(2.4,18.2),'R-BET3':(6.6,18.0),'R-BET4':(10.2,13.9),'R-BET5':(8.7,11.3),'R-BET6':(-9.6,7.5),'R-BET7':(-14.1,4.2)}
NEW_REJETS = {'R-VN1':(-10.1,18.0),'R-VN3':(9.2,17.4)}
DMIN = 8.0
