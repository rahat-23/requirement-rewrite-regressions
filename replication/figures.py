"""Render publication figures from results. Use embedded, editable vector text."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb
import numpy as np
from extract import ROOT,read
from pathlib import Path
OUT=ROOT/'figures';OUT.mkdir(exist_ok=True)
def data(name):return read(ROOT/'results'/(name+'.csv'))
ink='#153348';teal='#066A63';gold='#9C4014';light='#DFE9EF'
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','pdf.fonttype':42,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.major.size':0,'ytick.major.size':0})
def save(fig,name):
    fig.savefig(OUT/name,format='pdf',bbox_inches='tight',pad_inches=.045,metadata={'CreationDate':None,'ModDate':None});plt.close(fig)
tr=data('transfer');p=list(dict.fromkeys(r['origin'] for r in tr));m=np.array([100*int(r['retained'])/int(r['eligible']) for r in tr]).reshape(6,6)
fig,ax=plt.subplots(figsize=(5.5,3.4))
cm=LinearSegmentedColormap.from_list('transfer',['#f1f6f8','#9bcecb','#08635f'])
def luminance(rgb):
    rgb=np.asarray(rgb[:3])
    return np.dot([.2126,.7152,.0722],np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4))
def label_color(value):
    bg=luminance(cm(float(np.clip((value-60)/40,0,1))))+.05
    for color in [ink,'white','black']:
        fg=luminance(to_rgb(color))+.05
        if max(fg,bg)/min(fg,bg)>=4.5:
            return color
    raise ValueError('Insufficient contrast')
ax.imshow(m,cmap=cm,vmin=60,vmax=100,aspect='auto')
ax.set_xticks(range(6),p,fontsize=8);ax.xaxis.tick_top();ax.tick_params(pad=6)
ax.set_yticks(range(6),[f"{a} ({tr[6*j]['eligible']})" for j,a in enumerate(p)],fontsize=8)
ax.set_xticks(np.arange(-.5,6,1),minor=True);ax.set_yticks(np.arange(-.5,6,1),minor=True)
ax.grid(True,which='minor',color='white',lw=2);ax.tick_params(which='minor',length=0)
for i in range(6):
    for j in range(6):
        ax.text(j,i,('100' if i==j else f'{m[i,j]:.1f}'),ha='center',va='center',color=label_color(m[i,j]),fontweight='bold' if i==j else 'normal')
ax.set_xlabel('Target profile',labelpad=9,weight='bold');ax.xaxis.set_label_position('top')
ax.set_ylabel('Origin profile (qualifying groups)',labelpad=8,weight='bold')
save(fig,'Fig1.pdf')
z=[v for v in data('sampling_summary') if v['profile'] in p+['All35','Six']]
fig,ax=plt.subplots(figsize=(5.0,3.1));ax.set_xlim(35,137);ax.set_ylim(-.75,7.8)
ax.set_yticks(range(8),[r['profile'] if r['profile']!='Six' else 'All six' for r in z][::-1])
ax.set_xticks([40,60,80,100,120]);ax.grid(axis='x',color=light,zorder=0)
for i,row in enumerate(z[::-1]):
    a,b=int(row['full']),float(row['uniform'])
    ax.plot([a,b],[i,i],color='#9CADB3',lw=2,zorder=1)
    ax.plot(a,i,'o',color=teal,ms=6,zorder=3,label='Complete group' if i==0 else None)
    ax.plot(b,i,'D',color=gold,ms=5,zorder=3,label='One random statement' if i==0 else None)
    ax.text(a-2.5,i,str(a),ha='right',va='center',fontsize=8,color=teal)
    ax.text(b+2.5,i,f'{b:.1f}',ha='left',va='center',fontsize=8,color=gold)
ax.legend(ncol=2,loc='lower center',bbox_to_anchor=(.5,.98),frameon=False,handletextpad=.35,columnspacing=1.3,fontsize=8.5)
ax.set_xlabel('Qualifying rewrites among 177 split groups',labelpad=7)
save(fig,'Fig2.pdf')
d={r['group']:r for r in data('costs') if r['endpoint']=='Six'}
plt.rcParams['hatch.linewidth']=.5
fig,ax=plt.subplots(figsize=(4.9,2.85))
pols=['minimum','hybrid','bottleneck','gain','historical','number','random','loss']
names=['Minimum evidence','Fewest + history','Fewest options','Gain first','Loss by history','Numeric order','Random order','Loss first']
for j,k in enumerate(pols):
    a,b=[float(d[g][k]) for g in ['Accepted','Rejected']]
    ax.barh(j,a,color=ink,height=.64,label='Qualifying' if not j else None)
    ax.barh(j,b,left=a,color='#94CFC4',hatch='///',edgecolor='#164855',linewidth=0,height=.64,label='Other' if not j else None)
    ax.text(a+b+310,j,f'{a+b:,.0f}',ha='left',va='center',fontsize=8)
ax.set_yticks(range(8),names,fontsize=8.4);ax.set_xlim(0,22600)
ax.set_xticks([0,5000,10000,15000,20000],['0','5,000','10,000','15,000','20,000'],fontsize=8)
ax.set_axisbelow(True);ax.grid(axis='x',color=light)
ax.set_xlabel('Candidate rule entries read across 1,230 rewrites',labelpad=6)
ax.legend(ncol=2,frameon=False,bbox_to_anchor=(.46,1),loc='lower center',fontsize=8.5)
save(fig,'Fig3.pdf')
