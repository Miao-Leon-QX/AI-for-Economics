"""Optional rebuild of the technical note. See docs/README.md for dependencies."""
import io,csv,sys,json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from matplotlib import mathtext,rcParams,font_manager
from PIL import Image,ImageChops
rcParams['mathtext.fontset']='stix'
base=Path(__file__).resolve().parents[1]
title="Sharp Joint Bounds for Income Shortfalls from Ranked Group Means"
for name,f in [('tx','Serif'),('bd','Serif-Bold'),('sa','Sans'),('sb','Sans-Bold')]:
    fontdir=Path(font_manager.findfont("DejaVu Sans")).parent
    pdfmetrics.registerFont(TTFont(name,str(fontdir/('DejaVu'+f+'.ttf'))))
pdfmetrics.registerFontFamily('tx',normal='tx',bold='bd')
pdfmetrics.registerFontFamily('sa',normal='sa',bold='sb')
W,H=A4
left=51
cw=W-2*left
ink='#122B41'
body='#20394A'
teal='#006962'
sub='#486174'
grey='#C7D7D9'
pale='#EEF6F5'
origin=Path(sys.argv[1]) if len(sys.argv)>1 else Path('RankedShortfalls_note.pdf')
c=Canvas(str(origin),pagesize=A4,invariant=1)
c.setTitle(title)
c.setAuthor('Qixin Miao')
c.setSubject('Formalized joint identification and finite-population evidence')
y=0
def txt(x,t,s,f='sa',k=10,col=ink,side=0):
    c.setFillColor(colors.HexColor(col))
    c.setFont(f,k)
    [c.drawString,c.drawRightString,c.drawCentredString][side](x,H-t,s)
def rule(t,col=grey):
    c.setStrokeColor(colors.HexColor(col));c.setLineWidth(0.65)
    c.line(left,H-t,W-left,H-t)
def box(x,t,w,h,col):
    c.setFillColor(colors.HexColor(col));c.rect(x,H-t-h,w,h,fill=1,stroke=0)
def head(n,s):
    global y
    txt(left,34,'QIXIN MIAO     /     MATHEMATICAL ECONOMICS','sb',8,teal)
    txt(W-left,34,'RESEARCH NOTE      •      1.0.0','sa',8,sub,1)
    rule(44)
    rule(797)
    txt(left,815,'AI FOR MATHEMATICS     /     RANKED SHORTFALLS','sb',7.8,sub)
    txt(W-left,815,f'{n:02d}     /     06','sb',8,teal,1)
    y=80
    if s:
        txt(left,y,s,'bd',19)
        y+=18
def end():
    print('Content ends at',round(y,1))
    c.showPage()
def para(s,sz=10.55,after=7,fn='tx',col=body):
    global y
    a=Paragraph(s,ParagraphStyle('P',fontName=fn,fontSize=sz,leading=sz*1.45,
                  textColor=colors.HexColor(col),spaceAfter=0))
    _,h=a.wrap(cw,1000)
    a.drawOn(c,left,H-y-h)
    y+=h+after
def label(s):
    global y
    y+=13
    txt(left,y,s,'sb',11.6,teal)
    y+=8
def eq(s,k=13,after=10):
    global y
    b=io.BytesIO()
    mathtext.math_to_image('$'+s+'$',b,dpi=320,format='png',prop=font_manager.FontProperties(size=k),color=ink)
    im=Image.open(b).convert('RGB')
    im=im.crop(ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox())
    w,h=im.size
    sc=min(72/320,(cw-5)/w)
    y+=2
    c.drawImage(ImageReader(im),left+(cw-w*sc)/2,H-y-h*sc,width=w*sc,height=h*sc)
    y+=h*sc+after
def table(rows,widths,h=24,fs=8.8):
    global y
    for i,row in enumerate(rows):
        box(left,y,cw,h,ink if i==0 else (pale if i%2 else '#F7F9FB'))
        dx=left
        for item,width in zip(row,widths):
            txt(dx+7,y+h*0.65,item,'sb' if not i else 'sa',fs,'#FFFFFF' if not i else body)
            dx+=width
        y+=h
    y+=10
def note(s):
    para(s,9.0,8,'sa',sub)

head(1,'')
txt(left,85,'Sharp Joint Bounds for Income','bd',23)
txt(left,116,'Shortfalls from Ranked Group Means','bd',22)
txt(left,144,'Qixin Miao     •     ORCID 0009-0003-8664-632X     •     26 December 2026','sa',9.4,sub)
y=164
label('Question and main result')
para('Suppose a statistical agency reports the average income of each fifth of the population. A planner can calculate the cost of raising everyone to any chosen floor after replacing individual incomes by these averages. How large could the missing cost be at several floors in the <b>same</b> population?')
para('I derive a necessary and sufficient test for an arbitrary finite chain of ordered groups. A tridiagonal quadratic form describes all feasible one-sided shortfall and excess moments about group-specific benchmarks. A forward recursion constructs a population when the test succeeds. For centered benchmarks, a stability inequality controls the unobserved boundaries between groups.')
label('A counterexample to checking groups in pairs')
para('Take five equally weighted groups with successive means 0, 1, 2, 3 and 4. In each interior group, the largest possible mean shortfall relative to its own mean is 0.50. The table compares targets of 0.30, or 60% of this limit. A zero denotes a group concentrated at its mean.')
table([['Group 2','Group 3','Group 4','Common population'],['0.30','0.30','0','Feasible'],['0.30','0','0.30','Feasible'],['0','0.30','0.30','Feasible'],['0.30','0.30','0.30','Infeasible']],[88,88,88,220],22)
para('Every pair can meet the target. All three cannot. The exact largest common fraction is 2 − √2, or about 58.58%. A boundary chosen to make one group highly dispersed leaves its neighbor less room to disperse.')
label('Scope of the evidence')
para('The formal results cover finite weighted populations with freely divisible probability masses. World Bank quintile shares give 729 applications of the sharp bound. An independent check on 235 Belgian households compares grouped and individual top-up calculations. Neither exercise estimates a causal effect.')
note('Lean 4.33.1 and Mathlib v4.33.1  •  44 audited theorems  •  Python checks with exact rational arithmetic. The proof and replication materials accompany this note.')
end()

head(2,'1   From income floors to ordered groups')
para('For a fixed nominal floor z, the payment per person with income X is the positive part of z − X. Write the population share of group i as πᵢ and its mean as μᵢ. Replacing each person by the corresponding group mean gives the second expression below.')
eq(r'T(z)=\sum_i\pi_i\,\mathbb{E}_i[(z-X)_+],\qquad \widehat T(z)=\sum_i\pi_i(z-\mu_i)_+ .',14)
para('Within a group let u and v be the expectations of the shortfall and the excess at z. The identity μ = z + v − u implies that collapsing the group to its mean reduces its expected payment by min(u, v). This difference vanishes in any group that lies entirely on one side of z.')
label('The budget interpretation')
para('At the mean of an interior group in a ranked population, the groups below and above it lie on opposite sides of the floor. In the group containing the floor, the two moments coincide. Consequently')
eq(r'T(\mu_i)-\widehat T(\mu_i)=\pi_i u_i,\qquad u_i=\frac{1}{2}\mathbb{E}_i|X-\mu_i| .',14)
para('Thus the same joint test describes the possible errors at several policy floors. The floors are alternative scenarios. There is no summation of benefits across different policies. The exercise holds the original ranking and pre-transfer distribution fixed.')
label('One group with two possibly unequal moments')
para('Let b lie inside a support interval [l, h]. Set d = b − l and t = h − b. For nonnegative targets u and v at b, a finite probability law exists exactly when')
eq(r'u\leq d,\qquad v\leq t,\qquad t u+d v\leq d t .',14)
para('The pointwise inequality follows by considering X below and above b separately, then taking expectations. For sufficiency put masses u/d at l and v/t at h. Put the remaining probability at b. A zero width requires its corresponding moment to vanish, in which case the associated mass may be taken as zero.')
label('Joining the intervals')
para('Let L and R be the outside bounds. For n cells choose ordered separators from c₀ = L to cₙ ≤ R. Require each interval [cᵢ₋₁, cᵢ] to contain its benchmark bᵢ and the support of its group. Any final unused space can be included in the last interval. For mean benchmarks these conditions follow from ordered supports. For general benchmarks the bracketing condition is part of the model.')
note('Lean declarations include mean_balance, bounds, realize, collapse_gap and budget_gap. Exact population sizes and indivisible survey weights would impose additional restrictions.')
end()

head(3,'2   A complete joint feasibility test')
para('Write uᵢ = pᵢ² and vᵢ = qᵢ², taking nonnegative roots. Use b₀ = L and bₙ₊₁ = R. Define the following quadratic form on n + 1 real coordinates.')
eq(r'E(x)=\sum_{j=0}^{n}(b_{j+1}-b_j)x_j^2-\sum_{i=1}^{n}(p_i x_{i-1}+q_i x_i)^2 .',15)
label('Theorem 1   Joint feasibility')
para('A common chain of finite, ordered probability laws with the specified moments exists if and only if E(x) is nonnegative for every x. Equivalently, the following left-to-right recursion succeeds. It uses a constant number of real arithmetic operations per group.')
para('<b>Algorithm.</b> Start with l = L. For the current group set d = b − l and Δ = d − p². Reject if Δ is negative, or if Δ is zero and pq is nonzero. Otherwise define')
eq(r'\alpha=pq/\Delta\quad(\Delta>0),\qquad \alpha=0\quad(\Delta=0),\qquad c=b+q^2+\Delta\alpha^2 .',13)
para('Replace l by c and continue. Accept when the last value does not exceed R. For an empty chain the test is simply L ≤ R. This convention permits ties and degenerate groups.')
label('Proof')
para('<b>Necessity.</b> For a feasible interval the one-group conditions on page 2 imply the inequality below. When d − p² is positive this follows by completing the square. When it vanishes the determinant condition forces pq = 0.')
eq(r'd x^2+t y^2-(p x+q y)^2\geq 0 .')
para('Sum over intervals. The unused terminal contribution is nonnegative. The resulting expression is E(x).')
para('<b>Sufficiency.</b> Nonnegativity for every vector implies a nonnegative first pivot by testing the first coordinate alone. If the pivot is zero, varying that coordinate with the next fixed at one forces pq = 0. For the cut selected by the recursion, Δα = pq, so')
eq(r'd x^2+(c-b)y^2-(p x+q y)^2=\Delta(x-\alpha y)^2 .',13)
para('The selected interval satisfies the moment inequalities and has a finite law by the construction on page 2. Setting x = αy proves that the remaining form, now starting at c, is nonnegative. Induction completes the proof.')
note('Lean declarations include joint_iff, scan_iff, pivot_test, cut_box and residual. The recurrence avoids any numerical tolerance when rational moments and endpoints are supplied.')
end()


head(4,'3   Stability and a closed-form threshold')
label('Theorem 2   Recovering admissible separators')
para('Take each benchmark equal to its group mean and write uᵢ = vᵢ. For any test vector x define an alternating prediction starting at P₀ = Lx₀. Every admissible sequence of separators satisfies')
eq(r'P_i=b_i(x_{i-1}+x_i)-P_{i-1},\qquad (c_i x_i-P_i)^2\leq(c_i-L)\,E(x).',13.4)
para('A null vector with nonzero coordinates therefore fixes every such cut. For small positive energy the same inequality bounds the error in estimating the cut by Pᵢ/xᵢ. A coordinate close to zero may give a weak bound.')
para('<b>Proof.</b> With the two widths d and t for a cell and neighboring coordinates x and y, the local energy D satisfies')
eq(r'(d+t)D=(d x-t y)^2+[dt-(d+t)u](x+y)^2 .',13.5)
para('The bracket is nonnegative. The signed prediction errors at two consecutive cuts add to the negative of dx − ty. The error at each cut is therefore an alternating sum of local discrepancies. Cauchy–Schwarz bounds its square by the sum of the interval lengths times the partial energy. The latter is at most the full energy. Zero-width terms vanish.')
label('Theorem 3   Three interior quintiles')
para('For five ordered groups let a, b, c, d be the strictly positive consecutive mean differences. The three individual caps are H(a,b), H(b,c), H(c,d), where H(x,y) = xy/(x+y). The outside groups can be concentrated at their means. The largest fraction of all three caps attainable simultaneously is')
eq(r'\lambda_*=\frac{1}{1+\sqrt{\psi}}, \qquad \psi=\frac{ac}{(a+b)(b+c)}+\frac{bd}{(b+c)(c+d)} .',15)
para('<b>Proof.</b> For a fraction s between zero and one, give the outside two interior groups exactly their target shortfalls. Maximizing the widths available to the middle group leaves V(a,b,s) and V(d,c,s), where')
eq(r'V(a,b,s)=\frac{b(a+b)(1-s)}{a+(1-s)b} .',13.5)
para('The middle target sH(b,c) must fit under the cap formed by these two remaining widths. For s below one this is equivalent to s²ψ ≤ (1 − s)². At one the widths vanish. Feasibility is preserved when targets decrease by mixing with a point mass at the mean. Thus the same answer applies to lower requirements. Since 1 − ψ = bc(a+b+c+d)/[(a+b)(b+c)(c+d)], the fraction lies strictly between one half and one.')
note('Lean declarations include cut_stability, triple_box, slack_iff, simultaneous_iff, attained, fraction_range and pairs_do_not_suffice.')
end()

head(5,'4   Checks with open economic data')
label('World Development Indicators, 2015–2024')
para('The five published shares yield 729 complete economy-year records from 151 economies after removal of aggregates. Each mean is five times the corresponding share divided by the sum of the shares. A common rescaling leaves the threshold unchanged. Each record receives equal weight.')
rows=list(csv.DictReader((base/'results/bounds.csv').open(encoding='utf-8')))
pop=[float(i['lambda_feasible']) for i in rows]
hist=[sum(i/1000<=p<(i+1)/1000 for p in pop) for i in range(546,574)]
y+=4
txt(left,y+6,'Frequency by joint threshold, 0.1 percentage point bins','sb',9.2)
y+=24
chartW=cw-21
inc=chartW/len(hist)
for tick in [0,25,50,75]:
    ytick=y+82-tick*1.03
    box(left+9,ytick,cw-21,0.4,grey)
    txt(left+6,ytick+2,str(tick),'sa',7,sub,1)
for j,k in enumerate(hist):
    ht=k*1.03
    box(left+9+j*inc,y+82-ht,inc-1.5,ht,teal if j+546==558 else '#80AEBA')
for j in range(0,29,4):
    txt(left+9+j*inc,y+95,f'{(j+546)/10:.1f}%','sa',8.1,sub,2)
txt(W-left-10,y+13,'Median   55.88%','sb',9,teal,1)
y+=108
para('The estimates range from 54.72% to 57.27%. In the China 2022 record the threshold is 56.21%. This figure is a limit on the simultaneous fractions of three distinct maxima. It does not measure a budget saving or an observed rate of deprivation.')
para('For every record a rational atomic population meets a lower endpoint and a rational vector gives negative energy at an upper endpoint only 10⁻¹² higher. Under a sensitivity assumption of ±0.05 percentage point error per displayed share, conservative interval arithmetic encloses the record median between 55.46% and 56.31%. These are deterministic sensitivity bounds. Survey sampling error is outside the exercise.')
label('Engel household incomes, Belgium, 1857')
para('The 235 observations form five income groups of 47 households. Amounts are annual Belgian francs. Each row applies a common floor to the full sample at the indicated group mean. The last two columns use all 235 observations.')
table([['Quintile','Floor','Within-group gap','Separate cap','Full cost','Grouped cost'],
    ['2','689.06','23.67','95.54','42.76','38.03'],
    ['3','881.10','19.29','97.87','118.70','114.84'],
    ['4','1,080.70','41.94','154.40','242.99','234.60']],[64,70,110,87,72,90],21,8.4)
para('For the third floor, using group means misses 3.8586 francs per household, exactly one fifth of the unrounded within-group shortfall. The observed vector passes the joint test. The historical sample illustrates the aggregation error and carries no claim of contemporary representativeness.')
note('The WDI series can refer to income or consumption. Repeated observations, incomplete coverage and survey differences rule out interpreting the pooled distribution as an international ranking.')
end()

head(6,'5   Related work and reproducibility')
label('Mathematical context')
para('The one-group inequalities are elementary consequences of bounded support and a given mean. They are related to results for mean absolute deviation and extremal distributions [1]. The shared-cut geometry also underlies the literature on upper bounds for the Gini coefficient from grouped incomes [2]. Banks, Glinnan and Komarova study sharp identification with incomplete and interval-valued observations [3].')
para('The positive semidefinite test is consistent with classical results on sparse positive semidefinite matrices and chordal graphs [4]. The contribution examined here is the specific joint income-shortfall formulation, its constructive zero-pivot rule, a quantitative bound on the hidden cuts and a closed-form simultaneous fraction for three interior groups. No universal claim of priority is made.')
label('Verification scope')
para('The single Lean source formalizes the finite distribution model, the general equivalence, centered stability, the exact three-group formula, the pairwise counterexample and the aggregation identity. Each of 44 named theorems was audited. The only axioms reported were propext, Classical.choice and Quot.sound. The module was replayed from its Mathlib imports.')
para('The Python calculations, data provenance, survey interpretation and literature assessment are outside the Lean proof. A second Python checker validates the two rational certificates for each row using only the supplied data and elementary operations. The code archive provides replay instructions, an immutable data snapshot and input hashes.')
label('References and data')
refs=[
('1','E. Roos et al. (2022). Tight tail probability bounds for distribution-free decision making. European Journal of Operational Research 299, 931–944.','https://doi.org/10.1016/j.ejor.2021.12.010'),
('2','P. Shi and A. R. Zhang. Methods to Calculate the Upper Bound of Gini Coefficient Based on Grouped Data and the Result for China. arXiv 1305.4896.','https://arxiv.org/abs/1305.4896'),
('3','J. Banks, T. Glinnan and T. Komarova. Bounds on inequality with incomplete data. arXiv 2512.07709.','https://arxiv.org/abs/2512.07709'),
('4','J. Agler, J. W. Helton, S. McCullough and L. Rodman (1988). Positive semidefinite matrices with a given sparsity pattern. Linear Algebra and its Applications.','https://doi.org/10.1016/0024-3795(88)90240-6'),
('5','World Bank, Poverty and Inequality Platform. World Development Indicators, income shares by quintile. Extracted 26 December 2026. CC BY 4.0.','https://data.worldbank.org/indicator/SI.DST.FRST.20'),
('6','Engel (1857) food expenditure data, statsmodels 0.14.6 distribution. The income field is used in this analysis. Public domain.','https://www.statsmodels.org/stable/datasets/generated/engel.html')]
for i,s,u in refs:
    para(f'[{i}]  {s}  <link color="#006962" href="{u}">Source ↗</link>',9.1,5,'sa')
label('Authorship')
note('Qixin Miao. OpenAI Codex assisted with derivation, Lean formalization, implementation, numerical checks and preparation of the text. This research note accompanies the software release.')
end()
c.save()

