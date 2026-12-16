import sys; sys.path.insert(0,'/tmp/scripts')
import ezdxf, math, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from myrender import collect, color, text_items
from floors import FRAMES, ANCHOR, ANCHOR_A
def render_local(doc, k, fname, box=(-18,-8,18,21), w=26, dpi=80, extra=None, msp=None, anchors=None):
    msp = msp or doc.modelspace()
    ax0,ay0=(anchors or ANCHOR)[k]; out={}
    collect(msp,(box[0]+ax0,box[1]+ay0,box[2]+ax0,box[3]+ay0),out)
    h=w*(box[3]-box[1])/(box[2]-box[0])
    fig=plt.figure(figsize=(w,h)); ax=fig.add_axes([0,0,1,1])
    for l in sorted(out,key=lambda l:color(l)[1]):
        c,lw=color(l)
        ax.add_collection(LineCollection([[(x-ax0,y-ay0) for x,y in s] for s in out[l]],colors=c,linewidths=lw))
    for x,y,s,hh,l in text_items(msp,(box[0]+ax0,box[1]+ay0,box[2]+ax0,box[3]+ay0)):
        c=color(l)[0] if color(l)[0]!="#b0b0b0" else "#666666"
        ax.text(x-ax0,y-ay0,s[:50],fontsize=max(4,min(8,hh*40)),color=c)
    for g in range(math.ceil(box[0]),int(box[2])+1):
        ax.axvline(g,color='#ffd080',lw=0.3,zorder=0); ax.text(g+0.05,box[1]+0.1,str(g),fontsize=7,color='#c08000')
    for g in range(math.ceil(box[1]),int(box[3])+1):
        ax.axhline(g,color='#ffd080',lw=0.3,zorder=0); ax.text(box[0]+0.05,g+0.05,str(g),fontsize=7,color='#c08000')
    if extra: extra(ax)
    ax.set_xlim(box[0],box[2]); ax.set_ylim(box[1],box[3]); ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(fname,dpi=dpi); plt.close(fig)
if __name__=='__main__':
    doc=ezdxf.readfile(sys.argv[1])
    for k in sys.argv[3].split(','):
        render_local(doc,k,f"{sys.argv[2]}/L_{k}.png")
