# mette in coda a joi_alzata_pose.h la griglia dell'affondo: [posizione di lato][avanti][posa]
exec(open('/home/user/v698/alz/asim.py').read().split('\nif __name__')[0])
import pickle
R=pickle.load(open('/home/user/v698/alz/griglia2.pkl','rb')); T={(x,y,s):l for x,y,s,l in R}
GX_=(-.20,-.38,-.56); GY_=(.0,-.16,-.32); SC=(0,0,0,0,0,0); N=('amezza','af0','af1','af2','af3','af4')
D=lambda v,i: '%.1f'%np.degrees(v[i]); X=lambda x: '{'+', '.join('%.3f'%t for t in x)+'}'
o=['// l\'affondo per il piede atterrato a [x][y] metri dal ginocchio d\'appoggio: '+str(GX_)+' di lato, '+str(GY_)+' avanti','static const double GRI_X[3] = {%s}, GRI_Y[3] = {%s};'%(', '.join(map(str,GX_)),', '.join(map(str,GY_))),'static const Posa GRIGLIA[3][3][6] = {']
for x in GX_:
    o.append(' {')
    for y in GY_:
        o.append('  {')
        for i,n in enumerate(N):
            v=T[x,y,SC[i]][i][1]; faia(v)
            o.append('   {"%s", {%s}, {%s}, %s, %s, %s, %s, %s, %s},'%(n,', '.join(D(v,i) for i in(1,2,3)),', '.join(D(v,i) for i in range(4,35)),X(d.subtree_com[0]),X(P('tibia_l')),X(P('calcn_r')),X(P('toes_r')),X(P('toes_l')),X(P('calcn_l'))))
        o.append('  },')
    o.append(' },')
o.append('};'); f='/home/user/mydrugs/joi_matrix/motore_c/joi_alzata_pose.h'; t=open(f).read().split("// l'affondo per il piede")[0]; open(f,'w').write(t+'\n'.join(o)+'\n'); print(len(o))
