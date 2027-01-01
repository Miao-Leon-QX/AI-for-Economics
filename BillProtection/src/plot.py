"""Optional regeneration of the two presentation figures. Requires Matplotlib."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
navy='#15344A';teal='#007C77';orange='#B45120';grey='#597081';grid='#D7E3E7'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'axes.labelcolor':navy,
                     'axes.edgecolor':grid,'xtick.color':grey,'ytick.color':grey,
                     'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False,
                     'axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0})
def read(x):
    with (ROOT/'results'/x).open() as f:return list(csv.DictReader(f))
def save(f,name):
    f.savefig(ROOT/'figures'/name,dpi=200,facecolor='white')
    plt.close(f)
def panel():
    curve=[r for r in read('curves.csv') if r['cap_Wh']=='10000' and 328<=int(r['k'])<=336]
    f,(a,b)=plt.subplots(1,2,figsize=(10.4,3.55),gridspec_kw={'width_ratios':[1.14,1]})
    f.subplots_adjust(left=.08,right=.965,bottom=.19,top=.80,wspace=.31)
    a.set_title('A    Same maximum, different curves',loc='left',fontweight='bold',fontsize=12,pad=16)
    a.grid(axis='y',color=grid,linewidth=.7)
    x=[int(r['k']) for r in curve]
    for field,label,sty,col in [('three_ticks','Three groups','s--',teal),('full_ticks','All intervals','o-',navy)]:
        a.plot(x,[int(r[field])/3700000000 for r in curve],sty,color=col,label=label,ms=4,lw=1.9)
    a.legend(frameon=False,fontsize=9,loc='lower center',ncol=1)
    a.set_xlabel('Number of accounts in the bound, k',labelpad=7)
    a.set_xticks(x[::2])
    a.text(332,153.76,'153,695.20 EUR',ha='center',fontsize=9,color=teal,fontweight='bold')
    a.set_ylim(152.06,153.96)
    a.set_ylabel('Exposure less offsets (EUR thousands)')
    b.set_title('B    Minimum exact report size',loc='left',fontweight='bold',fontsize=12,pad=16)
    rows=[r for r in read('calendar.csv') if r['side']=='1']
    b.grid(axis='x',color=grid,linewidth=.7)
    for i,r in enumerate(rows):
        val=int(r['minimum'])
        b.plot([3,val],[i,i],lw=2,color=grid)
        b.scatter(3,i,s=43,color=teal,zorder=3); b.scatter(val,i,s=45,color=orange,zorder=3)
        b.text(val+9,i,str(val),va='center',color=orange,fontweight='bold',fontsize=10)
    b.text(3,3.47,'3 groups in every case',color=teal,fontsize=9,fontweight='bold')
    b.text(375,-.53,'Consecutive blocks',color=orange,fontsize=9,ha='right')
    b.set_xlim(-3,387);b.set_ylim(-.68,3.83);b.set_yticks(range(4),['1 kWh','5 kWh','10 kWh','25 kWh'])
    b.set_xlabel('Number of groups',labelpad=7)
    save(f,'panel.png')
def example():
    f,a=plt.subplots(figsize=(9.5,2.7))
    f.subplots_adjust(left=.04,right=.96,top=.93,bottom=.13)
    a.set_axis_off()
    for index,(q,title,p) in enumerate([([0,3,6],'Three original periods',1),([3,6],'Merge the first two',2),([9],'Merge all periods',3)]):
        u=3.26*index
        a.text(u,2.8,title,weight='bold',fontsize=11)
        cap=([2,2,2] if index==0 else ([4,2] if index==1 else [6]))
        total=[0]*3
        for i in range(3):
            for j,(x,c) in enumerate(zip(q,cap)):
                y=max(0,min(c,x-i*c));total[i]+=y
                x0=u+j*2.12/len(q)
                a.add_patch(plt.Rectangle((x0,1.88-i*.6),2.12/len(q)-.04,.54,
                   color=(teal if y==c else '#92CDC4' if y else '#EBF1F3')))
                a.text(x0+1.06/len(q)-.02,2.14-i*.6,str(y),ha='center',va='center',color='white' if y==c else navy,weight='bold')
            a.text(u+2.18,2.14-i*.6,'+ '+str(max(0,total[i]-3)),color=orange if total[i]>3 else grey,va='center',fontsize=10)
        a.text(u,.14,'Maximum credits  '+str(p),color=orange,weight='bold',fontsize=10)
    a.set_xlim(-.06,9.3);a.set_ylim(-.14,3.17)
    save(f,'example.png')
if __name__=='__main__':panel();example()
