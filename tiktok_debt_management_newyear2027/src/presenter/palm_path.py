# where the open palm of scene 2 is in every frame -> web/man_pts.js (picture pixels), so the glowing orb floats exactly above it
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from pup_lib import *; import pup_anim as an
p=Puppet('s2',0.3); r=[]
for k in range(an.SHOT['s2'][1]):
    t,q=an.pose('s2',k); d=dict(q['arms']); r.append(p.arm_pt('L_palm',(556,732),d['L_palm'],q) if 'L_palm' in d else None)
i=next(j for j,v in enumerate(r) if v); r=[v or r[i] for v in r]; print('first palm frame',i,'at 14.45 s',[round(v,1) for v in r[int(14.45*30)-343]],'at 15.5 s',[round(v,1) for v in r[int(15.5*30)-343]])
open(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/web/man_pts.js','w').write('// where the open palm is in every frame of scene s2 (picture pixels)\nwindow.PALM_S2 = '+json.dumps([[round(a,1),round(b,1)] for a,b in r]).replace(' ','')+';\n')
