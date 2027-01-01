# Joi MATRIX, pelle — meccanica a strati (Gate 2): elementi finiti assialsimmetrici (scikit-fem, BSD)
# per indentazione con punzone piatto; strato corneo la cui rigidezza dipende dall'idratazione;
# viscoelasticità lineare standard per lo scorrimento (creep). Uscita per i recettori: deformazione e
# energia di deformazione alla profondità dei recettori.
import numpy as np
import skfem as fe
from skfem.helpers import dot
from ..registro import p, FONTI

FONTI['JOHNSON85'] = 'Johnson KL. Contact mechanics. Cambridge University Press, 1985 (punzone piatto su semispazio: F = 2 a E/(1-nu^2) d).'

NU = p('pelle.poisson', 0.48, '-', (0.45, 0.495), 'SKIN-02', 'stimato', 'tessuto quasi incomprimibile a tempi brevi')
# strati: spessore (mm), modulo di Young a piccole deformazioni (kPa)
STRATI = {
    'corneo': (0.015, None),
    'epidermide_viva': (0.06, p('pelle.E.epidermide_viva', 1000.0, 'kPa', (100, 2000), 'SKIN-02', 'stimato')),
    'derma': (1.5, p('pelle.E.derma', 60.0, 'kPa', (10, 300), 'SKIN-02+AGACHE80', 'stimato',
                     'in vivo a piccole deformazioni; con la torsione (AGACHE80) valori più alti')),
    'ipoderma': (6.0, p('pelle.E.ipoderma', 2.0, 'kPa', (1, 10), 'SKIN-02', 'stimato')),
    'muscolo': (20.0, p('pelle.E.muscolo_riposo', 15.0, 'kPa', (5, 50), None, 'stimato')),
}
E_SC_SECCO = p('pelle.E.corneo_secco', 1.0e6, 'kPa', (3e5, 3e6), 'SKIN-02', 'stimato', 'circa 1 GPa a umidità bassa')
E_SC_UMIDO = p('pelle.E.corneo_idratato', 1.0e4, 'kPa', (3e3, 3e4), 'SKIN-02', 'stimato', 'circa 10 MPa idratato')


def E_corneo(idratazione):
    """Modulo dello strato corneo (kPa) da 0 (secco) a 1 (molto idratato): interpolazione logaritmica."""
    h = np.clip(idratazione, 0, 1)
    return float(np.exp((1 - h) * np.log(E_SC_SECCO) + h * np.log(E_SC_UMIDO)))


def _mesh(raggio_mm, strati, n_r=40):
    # griglia graduata: fitta vicino al punzone e in superficie
    R = max(25.0, 12 * raggio_mm)
    r = np.unique(np.concatenate([np.linspace(0, 2 * raggio_mm, n_r),
                                  2 * raggio_mm + (R - 2 * raggio_mm) * np.linspace(0, 1, 25) ** 2]))
    zs = [0.0]
    for nome, (h, _) in strati:
        n = max(3, int(np.ceil(h / max(0.01, min(h, raggio_mm / 4)))))
        n = min(n, 30)
        zs.extend(list(zs[-1] + h * (np.arange(1, n + 1) / n) ** (1.0 if h < 1 else 1.6)))
    z = -np.array(zs)
    m = fe.MeshTri.init_tensor(r, z[::-1])
    return m


def indentazione(raggio_mm=1.0, profondita_mm=0.05, idratazione=0.5, strati=None, omogeneo_kPa=None):
    """Forza (N) per un punzone piatto rigido senza attrito; restituisce anche il modulo efficace
    (kPa) dalla formula del semispazio omogeneo e il campo di deformazione."""
    if strati is None:
        strati = [(k, (h, E_corneo(idratazione) if k == 'corneo' else E)) for k, (h, E) in STRATI.items()]
    if omogeneo_kPa is not None:
        strati = [('omogeneo', (40.0, omogeneo_kPa))]
    m = _mesh(raggio_mm, strati)
    e = fe.ElementVector(fe.ElementTriP2())
    basis = fe.Basis(m, e, intorder=4)
    # modulo per elemento secondo la profondità del baricentro
    zc = -m.p[1, m.t].mean(0)
    lim = np.cumsum([h for _, (h, _) in strati])
    idx = np.minimum(np.searchsorted(lim, zc), len(strati) - 1)
    Ee = np.array([E for _, (_, E) in strati])[idx] * 1e3          # Pa (mm -> le forze escono in mN)
    lam_e = Ee * NU / ((1 + NU) * (1 - 2 * NU)); mu_e = Ee / (2 * (1 + NU))
    P0 = fe.Basis(m, fe.ElementTriP0(), intorder=4)
    lam_q = P0.interpolate(lam_e); mu_q = P0.interpolate(mu_e)

    @fe.BilinearForm
    def rigidezza(u, v, w):
        r = w.x[0] + 1e-9
        eu = [u.grad[0][0], u.grad[1][1], u.value[0] / r, u.grad[0][1] + u.grad[1][0]]
        ev = [v.grad[0][0], v.grad[1][1], v.value[0] / r, v.grad[0][1] + v.grad[1][0]]
        lam, mu = w['lam'], w['mu']
        tr_u = eu[0] + eu[1] + eu[2]; tr_v = ev[0] + ev[1] + ev[2]
        s = lam * tr_u * tr_v + 2 * mu * (eu[0] * ev[0] + eu[1] * ev[1] + eu[2] * ev[2]) + mu * eu[3] * ev[3]
        return s * 2 * np.pi * r

    K = rigidezza.assemble(basis, lam=lam_q, mu=mu_q)
    x = basis.zeros()
    punz = basis.get_dofs(lambda X: np.isclose(X[1], 0.0) & (X[0] <= raggio_mm + 1e-9))
    zmin = m.p[1].min()
    fondo = basis.get_dofs(lambda X: np.isclose(X[1], zmin))
    asse = basis.get_dofs(lambda X: np.isclose(X[0], 0.0))
    vincolati = np.unique(np.concatenate([fondo.all(), asse.all('u^1'), punz.all('u^2')]))
    x[punz.all('u^2')] = -profondita_mm
    u = fe.solve(*fe.condense(K, np.zeros(K.shape[0]), x=x, D=vincolati))
    reaz = K @ u
    F_N = -reaz[punz.all('u^2')].sum() * 1e-6                   # Pa * mm^2 -> N
    E_eff = F_N / (2 * raggio_mm * 1e-3 * profondita_mm * 1e-3) * (1 - NU ** 2) / 1e3   # kPa
    return dict(forza_N=F_N, E_efficace_kPa=E_eff, u=u, basis=basis, mesh=m)


def deformazione_a(prof_mm, r_mm, ris):
    """Deformazione verticale e energia di deformazione approssimate in un punto (per i recettori)."""
    b = ris['basis']; u = ris['u']
    pr = b.probes(np.array([[r_mm], [-prof_mm]]))
    return pr @ u


class Viscoelastico:
    """Solido lineare standard: deformazione sotto pressione costante (creep) con risposta immediata
    e ritardata; i tempi tipici di scorrimento della pelle sono di qualche secondo."""

    def __init__(self):
        self.frazione_ritardata = p('pelle.creep.frazione_ritardata', 0.4, '-', (0.2, 0.6), 'SKIN-02', 'stimato')
        self.tau = p('pelle.creep.tau', 1.5, 's', (0.5, 5), 'SKIN-02', 'stimato')

    def creep(self, t, istantanea):
        return istantanea * (1 + self.frazione_ritardata / (1 - self.frazione_ritardata) * (1 - np.exp(-t / self.tau)))
