"""Draw the paired rating matrices from the counts produced by grouped.py."""
from pathlib import Path
import csv
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'results'/'confusion.csv').open(encoding='utf-8')))
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'text.color':'#162f42'})
fig=plt.figure(figsize=(5.85,2.33))
for i,(x,y,w,h,dim,labels,ttl) in enumerate([
  (.171,.168,.307,.537,'meaning',['preserved','changed','unclear'],'a   Meaning'),
  (.681,.168,.313,.537,'quality',['better','similar','worse'],'b   Writing quality')]):
 ax=fig.add_axes([x,y,w,h]);ax.set_xlim(0,3);ax.set_ylim(3,0);ax.axis('off')
 fig.text(x-.13,.931,ttl,size=10,weight='bold',ha='left',va='center')
 fig.text(x+w/2,.826,'Rater B',size=8.7,ha='center',va='center')
 fig.text(x-.151,y+h/2,'Rater A',size=8.7,rotation=90,ha='center',va='center')
 mat={(r['A'],r['B']):int(r['n']) for r in rows if r['dimension']==dim and r['group']=='all'}
 assert sum(mat[a,b] for a in labels for b in labels)==120
 for j,a in enumerate(labels):
  ax.text(-.09,j+.5,a.title(),va='center',ha='right',fontsize=7.7)
  ax.text(j+.5,-.13,a.title(),va='center',ha='center',fontsize=7.8)
  for k,b in enumerate(labels):
   n=mat[a,b];col='#eff3f6' if n==0 else '#106365' if j==k else '#f4d9ad'
   ax.add_patch(Rectangle((k,j),1,1,facecolor=col,edgecolor='white',linewidth=1.35))
   ax.text(k+.5,j+.5,str(n),fontsize=10.1,weight='bold' if n else 'normal',color=('#465C69' if n==0 else 'white' if j==k else '#4a3414'),ha='center',va='center')
 fig.text(x+0.5*w,.076,['85 matches in 120 pairs','77 matches in 120 pairs'][i],ha='center',va='center',fontsize=8.2,weight='bold')
fig.savefig(root/'results'/'Fig4.pdf',metadata={'CreationDate':None,'ModDate':None,'Title':'Independent ratings of 120 cFE rewrite pairs by two coauthors'})
