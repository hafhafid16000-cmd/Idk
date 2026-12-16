import sys; sys.path.insert(0,'/tmp/scripts')
import ezdxf, matplotlib; matplotlib.use('Agg')
from render_local import render_local
from floors import ANCHOR_A, LEVELS
from PIL import Image
d=ezdxf.readfile(sys.argv[1]); out=sys.argv[2]
names={'SS':'01_SOUS-SOL','ES':'02_ENTRESOL','RDC':'03_RDC','E1':'04_ETAGE1','E2':'05_ETAGE2','E3':'06_ETAGE3','E4':'07_ETAGE4','E5':'08_ETAGE5','E6':'09_ETAGE6','TOIT':'10_TERRASSE'}
files=[]
for k in LEVELS:
    f=f"{out}/{names[k]}.png"
    render_local(d,k,f,box=(-18,-8,18,21),w=20,dpi=110,anchors=ANCHOR_A); files.append(f)
ims=[Image.open(f).convert('RGB') for f in files]
ims[0].save(f"{out}/PLANCHES_DESENFUMAGE.pdf",save_all=True,append_images=ims[1:],resolution=110)
print('ok')
