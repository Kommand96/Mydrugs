/* joi_hrr.c — memoria associativa di Joi 6.5 in rappresentazioni olografiche ridotte (HRR) con filtro di Kalman completo.
 *
 * Licenza GPL-3.0 (come Joi). Compilato in WebAssembly (compila_wasm_hrr.sh) e usato dalla pagina in modo sincrono.
 *
 * Modello (d = 1024 componenti per traccia, i "neuroni" di una traccia):
 *  - ogni simbolo e' un vettore unitario (|X_f| = 1 a ogni frequenza, norma 1) generato dal suo seme a 64 bit;
 *  - un fatto (soggetto, relazione, oggetto) e' il vettore h = s ⊛ r ⊛ o (convoluzione circolare: gli spettri si moltiplicano);
 *  - la memoria guarda l'ampiezza y = <T, h> della traccia T lungo h: +1 vero, -1 falso, 0 non piu' vero;
 *  - traccia attiva: stato gaussiano T ~ N(m, Λ^-1), Λ = alpha I + G / r, G = Σ w_i h_i h_i^T, b = Σ w_i y_i h_i.
 *    Ogni scrittura e' un passo di Kalman esatto con covarianza piena 1024 × 1024, in forma d'informazione:
 *    aggiornamento di rango 1 della fattorizzazione di Cholesky (Λ = R^T R, stabile) e media m = Λ^-1 b / r;
 *  - quando la capacita' libera alpha · h^T Λ^-1 h scende sotto una soglia, la traccia si chiude: resta la sola media
 *    (1024 numeri, la lettura resta quella del Kalman) e se ne apre una nuova (neurogenesi);
 *  - nel sonno: oblio (G, b scalati), scelta bayesiana del rumore r per evidenza marginale, nuova fattorizzazione esatta.
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#define ESPORTA EMSCRIPTEN_KEEPALIVE
#else
#define ESPORTA
#endif

#define D 1024
#define DM (D / 2 + 1)

/* ---------------------------------------------------------------- FFT complessa radice 2 (D = 1024) */
static float tw_re[D / 2], tw_im[D / 2];
static int rev[D];
static int fft_pronta = 0;
static void fft_prepara(void) {
  for (int k = 0; k < D / 2; k++) { double a = -2.0 * M_PI * k / D; tw_re[k] = (float)cos(a); tw_im[k] = (float)sin(a); }
  int lg = 0; while ((1 << lg) < D) lg++;
  for (int i = 0; i < D; i++) { int r = 0; for (int b = 0; b < lg; b++) if (i & (1 << b)) r |= 1 << (lg - 1 - b); rev[i] = r; }
  fft_pronta = 1;
}
/* inversa = 0: X_f = Σ x_n e^{-2πi fn/D}; inversa = 1: x_n = (1/D) Σ X_f e^{+2πi fn/D} */
static void fft(float* re, float* im, int inversa) {
  if (!fft_pronta) fft_prepara();
  for (int i = 0; i < D; i++) { int j = rev[i]; if (j > i) { float t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
  for (int len = 2; len <= D; len <<= 1) {
    int meta = len >> 1, passo = D / len;
    for (int i = 0; i < D; i += len)
      for (int k = 0; k < meta; k++) {
        float wr = tw_re[k * passo], wi = inversa ? -tw_im[k * passo] : tw_im[k * passo];
        float ur = re[i + k], ui = im[i + k];
        float vr = re[i + k + meta] * wr - im[i + k + meta] * wi, vi = re[i + k + meta] * wi + im[i + k + meta] * wr;
        re[i + k] = ur + vr; im[i + k] = ui + vi; re[i + k + meta] = ur - vr; im[i + k + meta] = ui - vi;
      }
  }
  if (inversa) for (int i = 0; i < D; i++) { re[i] /= D; im[i] /= D; }
}

/* ---------------------------------------------------------------- simboli: spettri pseudo-casuali di modulo 1 dal seme */
static uint64_t sm64(uint64_t* s) { uint64_t z = (*s += 0x9E3779B97F4A7C15ULL); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return z ^ (z >> 31); }
/* spettro del simbolo: |X_f| = 1 a ogni frequenza; X_0 e X_{D/2} valgono ±1 (spettro hermitiano, vettore reale),
 * le altre sono punti uniformi sul cerchio unitario (coppia uniforme nel disco, normalizzata: niente trigonometria) */
static void spettro(uint32_t lo, uint32_t hi, float* cr, float* ci) {
  uint64_t s = ((uint64_t)hi << 32) | lo;
  for (int f = 0; f < DM; f++) {
    if (f == 0 || f == D / 2) { cr[f] = (sm64(&s) >> 63) ? -1.0f : 1.0f; ci[f] = 0; continue; }
    double u, v, q;
    do { uint64_t z = sm64(&s); u = (double)(z >> 32) * (2.0 / 4294967296.0) - 1.0; v = (double)(z & 0xffffffffULL) * (2.0 / 4294967296.0) - 1.0; q = u * u + v * v; } while (q > 1.0 || q < 1e-12);
    q = 1.0 / sqrt(q); cr[f] = (float)(u * q); ci[f] = (float)(v * q);
  }
}
static float sre[D], sim_[D], ar[DM], ai[DM], xr[DM], xi[DM];
/* spettro del legame dei simboli bufS[0..n-1] (prodotto complesso) in ar, ai */
static void lega_spettro(const uint32_t* seeds, int n) {
  for (int f = 0; f < DM; f++) { ar[f] = 1; ai[f] = 0; }
  for (int i = 0; i < n; i++) {
    spettro(seeds[2 * i], seeds[2 * i + 1], xr, xi);
    for (int f = 0; f < DM; f++) { float a = ar[f] * xr[f] - ai[f] * xi[f], c = ar[f] * xi[f] + ai[f] * xr[f]; ar[f] = a; ai[f] = c; }
  }
}
/* vettore (dominio del tempo, norma 1) del legame dei simboli */
static void lega_tempo(const uint32_t* seeds, int n, float* out) {
  lega_spettro(seeds, n);
  for (int f = 0; f < DM; f++) { sre[f] = ar[f]; sim_[f] = ai[f]; if (f > 0 && f < D / 2) { sre[D - f] = ar[f]; sim_[D - f] = -ai[f]; } }
  sim_[0] = 0; sim_[D / 2] = 0;
  fft(sre, sim_, 1);
  for (int i = 0; i < D; i++) out[i] = sre[i];   /* norma: Σ x^2 = (1/D) Σ |X|^2 = 1 */
}

/* ---------------------------------------------------------------- stato */
static double alpha_ = 1.0, r_ = 0.05;
static float* R = 0;     /* fattore di Cholesky superiore, riga per riga: Λ = R^T R */
static float* G = 0;     /* Σ w h h^T (solo triangolo superiore) */
static double* b = 0;    /* Σ w y h */
static float* m = 0;     /* media della traccia attiva */
static double yy = 0, nOss = 0, sommaW = 0, capEma = 1.0;
static int nChiuse = 0, capChiuse = 0;
static float* chiuse = 0;     /* medie delle tracce chiuse, nChiuse × D */
static double* infoChiuse = 0; /* per traccia chiusa: n osservazioni, r, rumore ||m||^2/D */
static float tmp[D], tmp2[D], hx[D];

static void risolvi_media(void) {
  /* m = Λ^-1 b / r: R^T z = b/r (in avanti), poi R m = z (all'indietro) */
  double z[D];
  for (int i = 0; i < D; i++) z[i] = b[i] / r_;
  for (int k = 0; k < D; k++) { const float* Rk = R + (size_t)k * D; z[k] /= Rk[k]; double zk = z[k]; for (int i = k + 1; i < D; i++) z[i] -= Rk[i] * zk; }
  for (int k = D - 1; k >= 0; k--) { const float* Rk = R + (size_t)k * D; double s = z[k]; for (int i = k + 1; i < D; i++) s -= Rk[i] * (double)m[i]; m[k] = (float)(s / Rk[k]); }
}
static void azzera_attiva(void) {
  memset(R, 0, sizeof(float) * D * D); memset(G, 0, sizeof(float) * D * D);
  for (int i = 0; i < D; i++) R[(size_t)i * D + i] = (float)sqrt(alpha_);
  memset(b, 0, sizeof(double) * D); memset(m, 0, sizeof(float) * D);
  yy = 0; nOss = 0; sommaW = 0; capEma = 1.0;
}
ESPORTA int hrr_init(double alpha, double r) {
  alpha_ = alpha; r_ = r;
  if (!R) { R = malloc(sizeof(float) * D * D); G = malloc(sizeof(float) * D * D); b = malloc(sizeof(double) * D); m = malloc(sizeof(float) * D); }
  if (!R || !G || !b || !m) return 0;
  azzera_attiva();
  nChiuse = 0;
  return D;
}

/* buffer di scambio con JavaScript */
static float bufF[8][D];
static uint32_t bufS[2 * 4096];
ESPORTA float* hrr_buf(int i) { return bufF[i & 7]; }
ESPORTA uint32_t* hrr_semi(void) { return bufS; }

ESPORTA void hrr_fatto(int n, float* out) { lega_tempo(bufS, n, out); }

/* capacita' libera della traccia attiva lungo h: alpha · h^T Λ^-1 h (1 = vuota, 0 = piena) */
ESPORTA double hrr_capacita(const float* h) {
  double z[D], s = 0;
  for (int i = 0; i < D; i++) z[i] = h[i];
  for (int k = 0; k < D; k++) { const float* Rk = R + (size_t)k * D; z[k] /= Rk[k]; double zk = z[k]; s += zk * zk; for (int i = k + 1; i < D; i++) z[i] -= Rk[i] * zk; }
  return alpha_ * s;
}
/* varianza a posteriori dell'ampiezza lungo h nella traccia attiva: h^T Λ^-1 h */
ESPORTA double hrr_varianza(const float* h) { return hrr_capacita(h) / alpha_; }

/* scrittura: osservazione y = <T, h> + rumore N(0, r / w). Restituisce la capacita' libera prima della scrittura. */
ESPORTA double hrr_scrivi(const float* h, double y, double w) {
  double cap = hrr_capacita(h);
  capEma = 0.9 * capEma + 0.1 * cap;
  /* Λ += (w/r) h h^T: aggiornamento di rango 1 del fattore di Cholesky */
  double sc = sqrt(w / r_);
  for (int i = 0; i < D; i++) hx[i] = (float)(sc * h[i]);
  for (int k = 0; k < D; k++) {
    float* Rk = R + (size_t)k * D;
    double rkk = Rk[k], xk = hx[k];
    double rr = sqrt(rkk * rkk + xk * xk), c = rr / rkk, s = xk / rkk;
    Rk[k] = (float)rr;
    float cf = (float)c, sf = (float)s, ic = (float)(1.0 / c);
    for (int i = k + 1; i < D; i++) { float rki = (Rk[i] + sf * hx[i]) * ic; hx[i] = cf * hx[i] - sf * rki; Rk[i] = rki; }
  }
  for (int i = 0; i < D; i++) { float a = (float)(w * h[i]); float* Gi = G + (size_t)i * D; for (int j = i; j < D; j++) Gi[j] += a * h[j]; b[i] += w * y * h[i]; }
  yy += w * y * y; nOss += 1; sommaW += w;
  risolvi_media();
  return cap;
}
/* rimozione esatta di un'osservazione fatta in questa traccia (correzione di un fatto: «non mi piace piu'»):
 * Λ -= (w/r) h h^T con un aggiornamento di Cholesky al ribasso (rotazioni iperboliche). Restituisce 0, o -1 se Λ
 * non resterebbe definita positiva (in quel caso nulla e' cambiato). */
ESPORTA int hrr_rimuovi(const float* h, double y, double w) {
  double sc = sqrt(w / r_);
  float* Rcopia = malloc(sizeof(float) * D * D);
  if (!Rcopia) return -1;
  memcpy(Rcopia, R, sizeof(float) * D * D);
  for (int i = 0; i < D; i++) hx[i] = (float)(sc * h[i]);
  for (int k = 0; k < D; k++) {
    float* Rk = R + (size_t)k * D;
    double rkk = Rk[k], xk = hx[k], q = rkk * rkk - xk * xk;
    if (q <= 1e-12 * rkk * rkk) { memcpy(R, Rcopia, sizeof(float) * D * D); free(Rcopia); return -1; }
    double rr = sqrt(q), c = rr / rkk, s = xk / rkk;
    Rk[k] = (float)rr;
    float cf = (float)c, sf = (float)s, ic = (float)(1.0 / c);
    for (int i = k + 1; i < D; i++) { float rki = (Rk[i] - sf * hx[i]) * ic; hx[i] = cf * hx[i] - sf * rki; Rk[i] = rki; }
  }
  free(Rcopia);
  for (int i = 0; i < D; i++) { float a = (float)(w * h[i]); float* Gi = G + (size_t)i * D; for (int j = i; j < D; j++) Gi[j] -= a * h[j]; b[i] -= w * y * h[i]; }
  yy -= w * y * y; nOss -= 1; sommaW -= w;
  risolvi_media();
  return 0;
}
ESPORTA double hrr_capacita_media(void) { return capEma; }
ESPORTA double hrr_r(void) { return r_; }
/* solo per il confronto nelle prove: scrittura hebbiana (HRR classica, sovrapposizione m += w y h) e sua rimozione */
ESPORTA void hrr_scrivi_hebb(const float* h, double y, double w) { for (int i = 0; i < D; i++) m[i] += (float)(w * y * h[i]); nOss += 1; }
ESPORTA void hrr_rimuovi_hebb(const float* h, double y, double w) { for (int i = 0; i < D; i++) m[i] -= (float)(w * y * h[i]); nOss -= 1; }
ESPORTA double hrr_n_attiva(void) { return nOss; }

/* chiude la traccia attiva: ne resta la media */
ESPORTA int hrr_chiudi(void) {
  if (nChiuse == capChiuse) {
    capChiuse = capChiuse ? 2 * capChiuse : 16;
    chiuse = realloc(chiuse, sizeof(float) * D * capChiuse); infoChiuse = realloc(infoChiuse, sizeof(double) * 3 * capChiuse);
    if (!chiuse || !infoChiuse) return -1;
  }
  double q = 0; for (int i = 0; i < D; i++) q += (double)m[i] * m[i];
  memcpy(chiuse + (size_t)nChiuse * D, m, sizeof(float) * D);
  infoChiuse[3 * nChiuse] = nOss; infoChiuse[3 * nChiuse + 1] = r_; infoChiuse[3 * nChiuse + 2] = q / D;
  nChiuse++;
  azzera_attiva();
  return nChiuse - 1;
}
ESPORTA int hrr_ntracce(void) { return nChiuse + 1; }   /* l'ultima (indice nChiuse) e' sempre l'attiva */
static const float* media(int k) { return k < nChiuse ? chiuse + (size_t)k * D : m; }
ESPORTA float* hrr_media(int k) { return (float*)media(k); }
/* rumore di lettura di un fatto NON registrato nella traccia k: <m_k, h> ~ N(0, ||m_k||^2 / D) per h casuale unitario */
ESPORTA double hrr_rumore(int k) {
  if (k < nChiuse) return infoChiuse[3 * k + 2];
  double q = 0; for (int i = 0; i < D; i++) q += (double)m[i] * m[i]; return q / D;
}
ESPORTA double hrr_n_traccia(int k) { return k < nChiuse ? infoChiuse[3 * k] : nOss; }
ESPORTA double hrr_ampiezza(int k, const float* h) { const float* mk = media(k); double s = 0; for (int i = 0; i < D; i++) s += (double)mk[i] * h[i]; return s; }

/* slegamento: u_k = (legame dei semi)^# ⊛ m_k, cosi' <u_k, o> = <m_k, semi ⊛ o> per ogni oggetto o */
static float ure[D], uim[D];
ESPORTA void hrr_slega(int k, int n, float* out) {
  const float* mk = media(k);
  for (int i = 0; i < D; i++) { ure[i] = mk[i]; uim[i] = 0; }
  fft(ure, uim, 0);
  lega_spettro(bufS, n);
  for (int f = 0; f < DM; f++) {
    float c = ar[f], s = -ai[f];   /* coniugato */
    float a = ure[f] * c - uim[f] * s, bb = ure[f] * s + uim[f] * c;
    ure[f] = a; uim[f] = bb;
    if (f > 0 && f < D / 2) { ure[D - f] = a; uim[D - f] = -bb; }
  }
  uim[0] = 0; uim[D / 2] = 0;
  fft(ure, uim, 1);
  memcpy(out, ure, sizeof(float) * D);
}
/* punteggi <u, atomo(c)> per nc candidati (semi in bufS): nel dominio delle frequenze, senza FFT per candidato */
static float Ure[DM], Uim[DM];
ESPORTA void hrr_punteggi(const float* u, int nc, float* out) {
  for (int i = 0; i < D; i++) { ure[i] = u[i]; uim[i] = 0; }
  fft(ure, uim, 0);
  for (int f = 0; f < DM; f++) { Ure[f] = ure[f]; Uim[f] = uim[f]; }
  for (int c = 0; c < nc; c++) {
    spettro(bufS[2 * c], bufS[2 * c + 1], xr, xi);
    /* <u, x> = (1/D) Σ_f Re(U_f conj(X_f)), con simmetria hermitiana */
    double s = Ure[0] * xr[0] + Ure[D / 2] * xr[D / 2];
    float p = 0;
    for (int f = 1; f < D / 2; f++) p += Ure[f] * xr[f] + Uim[f] * xi[f];
    s += 2.0 * p;
    out[c] = (float)(s / D);
  }
}

/* ---------------------------------------------------------------- sonno
 * gamma: oblio (G, b, yy scalati); rgriglia: valori di r da confrontare per evidenza marginale.
 * out: [0] r scelto, [1] deriva max |m_online - m_esatta| (stesso r, prima dell'oblio), [2..2+ng) log-evidenze. */
static double cholesky_da_G(double r, double* logdet) {
  /* R^T R = alpha I + G / r (Cholesky superiore, a destra) */
  for (int i = 0; i < D; i++) { float* Ri = R + (size_t)i * D; const float* Gi = G + (size_t)i * D; for (int j = 0; j < i; j++) Ri[j] = 0; for (int j = i; j < D; j++) Ri[j] = (float)(Gi[j] / r); Ri[i] += (float)alpha_; }
  double ld = 0;
  for (int k = 0; k < D; k++) {
    float* Rk = R + (size_t)k * D;
    if (Rk[k] <= 0) return -1;
    float p = sqrtf(Rk[k]); Rk[k] = p; ld += 2.0 * log((double)p);
    float ip = 1.0f / p;
    for (int j = k + 1; j < D; j++) Rk[j] *= ip;
    for (int i = k + 1; i < D; i++) { float a = Rk[i]; if (a == 0) continue; float* Ri = R + (size_t)i * D; for (int j = i; j < D; j++) Ri[j] -= a * Rk[j]; }
  }
  *logdet = ld;
  return 0;
}
static double evidenza(double r, double logdet) {
  /* log p(y) = -½ yy/r + ½ b^T Λ^-1 b / r^2 - ½ log|Λ| + (D/2) log alpha - (n/2) log(2π r)  (pesi: costante in r, omessa) */
  double z[D], q = 0;
  for (int i = 0; i < D; i++) z[i] = b[i];
  for (int k = 0; k < D; k++) { const float* Rk = R + (size_t)k * D; z[k] /= Rk[k]; double zk = z[k]; q += zk * zk; for (int i = k + 1; i < D; i++) z[i] -= Rk[i] * zk; }
  return -0.5 * yy / r + 0.5 * q / (r * r) - 0.5 * logdet + 0.5 * D * log(alpha_) - 0.5 * nOss * log(2 * M_PI * r);
}
ESPORTA int hrr_sonno(double gamma, const double* rgriglia, int ng, double* out) {
  if (nOss == 0) { out[0] = r_; out[1] = 0; for (int i = 0; i < ng; i++) out[2 + i] = 0; return 0; }
  /* deriva della fattorizzazione aggiornata online rispetto a quella esatta (stesso r, prima dell'oblio) */
  float mOnline[D]; memcpy(mOnline, m, sizeof(mOnline));
  double ld;
  if (cholesky_da_G(r_, &ld) < 0) return -1;
  risolvi_media();
  double deriva = 0; for (int i = 0; i < D; i++) { double e = fabs((double)m[i] - mOnline[i]); if (e > deriva) deriva = e; }
  out[1] = deriva;
  /* oblio: le osservazioni vecchie pesano gamma volte meno */
  for (size_t i = 0; i < (size_t)D * D; i++) G[i] *= (float)gamma;
  for (int i = 0; i < D; i++) b[i] *= gamma;
  yy *= gamma; sommaW *= gamma;
  int best = -1; double bestE = -INFINITY;
  for (int g = 0; g < ng; g++) {
    if (cholesky_da_G(rgriglia[g], &ld) < 0) { out[2 + g] = -INFINITY; continue; }
    double e = evidenza(rgriglia[g], ld); out[2 + g] = e;
    if (e > bestE) { bestE = e; best = g; }
  }
  if (best >= 0) r_ = rgriglia[best];
  cholesky_da_G(r_, &ld);
  risolvi_media();
  out[0] = r_;
  return best;
}

/* ---------------------------------------------------------------- salvataggio e ripristino */
ESPORTA float* hrr_ptr_R(void) { return R; }
ESPORTA float* hrr_ptr_G(void) { return G; }
ESPORTA double* hrr_ptr_b(void) { return b; }
ESPORTA float* hrr_ptr_m(void) { return m; }
ESPORTA int hrr_n_chiuse(void) { return nChiuse; }
ESPORTA double* hrr_info_chiuse(void) { return infoChiuse; }
ESPORTA void hrr_stato(double* out) { out[0] = alpha_; out[1] = r_; out[2] = yy; out[3] = nOss; out[4] = sommaW; out[5] = capEma; out[6] = nChiuse; }
ESPORTA void hrr_imposta_stato(const double* in) { alpha_ = in[0]; r_ = in[1]; yy = in[2]; nOss = in[3]; sommaW = in[4]; capEma = in[5]; }
/* ripristino di una traccia chiusa: copia media e info dai buffer passati */
ESPORTA int hrr_aggiungi_chiusa(const float* mk, double n, double r, double rumore) {
  if (nChiuse == capChiuse) {
    capChiuse = capChiuse ? 2 * capChiuse : 16;
    chiuse = realloc(chiuse, sizeof(float) * D * capChiuse); infoChiuse = realloc(infoChiuse, sizeof(double) * 3 * capChiuse);
    if (!chiuse || !infoChiuse) return -1;
  }
  memcpy(chiuse + (size_t)nChiuse * D, mk, sizeof(float) * D);
  infoChiuse[3 * nChiuse] = n; infoChiuse[3 * nChiuse + 1] = r; infoChiuse[3 * nChiuse + 2] = rumore;
  return nChiuse++;
}
/* dopo aver ricopiato G e b: rifattorizza in modo esatto (nessuna deriva) */
ESPORTA int hrr_rifattorizza(void) { double ld; if (cholesky_da_G(r_, &ld) < 0) return -1; risolvi_media(); return 0; }
ESPORTA void* hrr_alloca(int byte) { return malloc(byte); }
ESPORTA void hrr_libera(void* p) { free(p); }
