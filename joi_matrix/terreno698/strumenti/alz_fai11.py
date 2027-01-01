import pickle,numpy as np
R=pickle.load(open('/home/user/v698/alz/passetti5.pkl','rb')); o=dict(np.load('/home/user/v698/alz/seq10.npz'))
for a,cx,l in R:
    if a==(.23,-.40,-.14,.045,.35):
        for n,v,e,t in l: o[n]=v; print(n,round(e,1),t[t.index('basso'):][:200].split('\n')[0]); print('   ',[x for x in t.split('\n') if 'sforzo' in x][0][:330])
np.savez('/home/user/v698/alz/seq11.npz',**o)
