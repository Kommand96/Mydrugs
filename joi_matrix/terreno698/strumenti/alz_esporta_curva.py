exec(open('/home/user/v698/alz/mani_b.py').read().split("\nif __name__=='__main__':")[0])
import pickle
R={a[3:5]:v for a,v,t in pickle.load(open('/home/user/v698/alz/chino3.pkl','rb'))}
o=['// la schiena resta curva e le mani a terra mentre il peso passa dietro le ginocchia: da lì il busto si srotola senza slancio','static const Posa CURVE[] = {']
S={a[:3]:v for a,v,*_ in pickle.load(open('/home/user/v698/alz/srotola3.pkl','rb'))}
for n,k in (('curva0',(-.18,-.05)),('curva1',(-.18,0.)),('curva2',(-.12,.025)),('srotola0',(-45,.05,'piegate')),('srotola1',(-30,.05,'piegate')),('srotola2',(-15,.05,'piegate'))):
    v=(R if len(k)==2 else S)[k]; faia(v); D=lambda i: '%.1f'%np.degrees(v[i]); X=lambda x: '{'+', '.join('%.3f'%t for t in x)+'}'; 
    o.append('  {"%s", {%s}, {%s}, %s, %s, %s, %s, %s, %s},'%(n,', '.join(D(i) for i in(1,2,3)),', '.join(D(i) for i in range(4,35)),X(d.subtree_com[0]),X(P('tibia_l')),X(P('calcn_r')),X(P('toes_r')),X(P('toes_l')),X(P('calcn_l'))))
o.append('};'); p='/home/user/mydrugs/joi_matrix/motore_c/joi_alzata_pose.h'; s=open(p).read(); i=s.find('// la schiena resta curva'); s=s[:i] if i>=0 else s; open(p,'w').write(s.rstrip()+'\n'+'\n'.join(o)+'\n')
