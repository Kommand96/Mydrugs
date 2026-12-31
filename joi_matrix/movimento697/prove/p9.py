from ik import *; from motore import *
c=Corpo(); V=C.c_int.in_dll(L,'joi_verifica'); z=np.zeros(128)
M=Motore(); M.avvia(c.q0,1e9)
for i in range(103): V.value=i in(0,1,2,100,101,102); M.passo(c.q0,z,z)
print(M.forze().round(1))
