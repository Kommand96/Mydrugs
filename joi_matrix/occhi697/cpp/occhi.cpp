// Joi 6.9.7 — gli occhi: vedi occhi.h. Le fonti dei numeri stanno in occhi697/LEGGIMI.md. GPL-3.0.
#include "occhi.h"
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <vector>
#include <algorithm>
namespace {
const int N = OC_N, NL = OC_LIV, NN = N * N; const double PI = M_PI, G = PI / 180;
const double CAMPO[NL] = {1.28, 5.6, 24, 100};                        // gradi: quattro campi concentrici, sempre più larghi e più grossi, come la retina
const double IPD = .062;                                               // distanza fra gli occhi (m)
inline double lim(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
inline float limf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
struct V3 { double x = 0, y = 0, z = 0; };
inline V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V3 operator*(double k, V3 a) { return {k * a.x, k * a.y, k * a.z}; }
inline double dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 croce(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline double lung(V3 a) { return sqrt(dot(a, a)); }
inline V3 vers(V3 a) { double n = lung(a); return n > 1e-12 ? (1 / n) * a : V3{0, -1, 0}; }
struct Assi { V3 r, u, f; };                                           // destra, su, avanti
inline V3 mondo(const Assi& A, V3 v) { return v.x * A.r + v.y * A.u + v.z * A.f; }
inline V3 locale(const Assi& A, V3 v) { return {dot(A.r, v), dot(A.u, v), dot(A.f, v)}; }
inline V3 dir(double az, double el) { return {cos(el) * sin(az), sin(el), cos(el) * cos(az)}; }
inline void angoli(V3 l, double& az, double& el) { az = atan2(l.x, l.z); el = atan2(l.y, sqrt(l.x * l.x + l.z * l.z)); }
inline double angolo(double a) { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; }
// ---- dal colore dello schermo ai recettori (primarie sRGB lineari → coni L M S di Hunt-Pointer-Estevez; bastoncelli: quota scotopica delle tre primarie)
const float LMS[3][3] = {{.31399022f, .63951294f, .04649755f}, {.15537241f, .75789446f, .08670142f}, {.01775239f, .10944209f, .87256922f}}, SCOT[3] = {.11f, 1.42f, .97f}, LUM[3] = {.2126f, .7152f, .0722f};
// ---- densità delle cellule gangliari (Watson 2014): recettori per grado², meridiano temporale; quota di cellule «nane»; distanza fra vicine dello stesso segno
double densita(double r) { return 2 * 14804.6 / (1 + r / 41.03) * (.9851 / ((1 + r / 1.058) * (1 + r / 1.058)) + (1 - .9851) * exp(-r / 22.14)) ; }
double passo_gangliari(double r) { return sqrt(2 / (sqrt(3.) * densita(r) / 2)); }              // gradi; metà accese e metà spente
// ---- pupilla: formula unificata di Watson e Yellott (2012)
double pupilla_ferma(double L, double area, double eta, int due) {
  double F = L * area * (due ? 1 : .1), p = pow(fmax(F, 1e-9) / 846, .41), D = 7.75 - 5.75 * p / (p + 2); return D + (eta - 28.58) * (.02132 - .009562 * D);
}
// soglie di luce (log10 cd/m²) di coni e bastoncelli in funzione del pigmento che manca (Dowling-Rushton: la soglia sale in proporzione)
const double S0_CONI = -2.35, S0_BAST = -5.0, A_CONI = 3.0, A_BAST = 19.0, T_CONI = 120, T_BAST = 400, I0_CONI = 2.0e4, I0_BAST = 1.6e7;      // secondi; troland che sbiancano metà del pigmento (scotopici per i bastoncelli)
// ---- filtri
void sfuma(const float* a, float* o, float* t, int r) {                 // tre scatole ≈ una gaussiana di σ ≈ r
  auto riga = [&](const float* s, float* d, int ps, int pd) { float k = 1.f / (2 * r + 1); float q = 0; for (int i = -r; i <= r; i++) q += s[std::min(std::max(i, 0), N - 1) * ps]; for (int i = 0; i < N; i++) { d[i * pd] = q * k; q += s[std::min(i + r + 1, N - 1) * ps] - s[std::max(i - r, 0) * ps]; } };
  for (int y = 0; y < N; y++) riga(a + y * N, t + y, 1, N);             // trasposta
  for (int y = 0; y < N; y++) riga(t + y * N, o + y, 1, N);
}
struct Mappe { std::vector<float> Y, C, RG, BY, gx, gy, loc; };           // contrasto di luce, opponenti, gradiente
struct Cosa { int classe = -1; double p[3], g, col[3], quando, fiducia; int volte = 0; };
struct Visto { V3 d; double t; };
const int GR = 16, GS = 32, LR = 24, NI = 2 * LR * LR * 3 + 6;      // zone di adattamento, zone della salienza, lato dei ritagli per riconoscere, ingressi della rete
}
struct Occhi {
  std::vector<float> im; double R0[9], P0[3]; unsigned long long s; bool fermi = false;
  Assi base, testa; V3 centro; double cy = 0, cp = 0, vcy = 0, vcp = 0, mcy = 0, mcp = 0;      // collo: giro, chino
  double az = 0, el = -.05, ver = 0, mver = 0, vver = 0, vaz = 0, vel = 0;           // occhi nella testa (rad), convergenza
  double fuoco = .5, mfuoco = .5, fuoco_rit[80]; int fi = 0;
  double pup = 4, mpup = 4, luce_rit[60]; int li = 0; double pal = 1, tpal = 0, prossimo = 2; int chiudi = 0; double onda = 0;
  int stato = OS_FISSA; double st = 0, sd = 0, a0, e0, a1, e1; V3 bers; double tfissa = 0, dura = .3, decidi = 0, soglia_lat = 0; bool deciso = false; double micro = .5, dritto = 0;
  double lum = 50, tro = 500, pc[3] = {1, 1, 1}, pr = 1, Aad[3] = {30, 30, 30}, mel = .3; double soglia = -1; float adat[2][GR * GR][4]; float pig[2][GR * GR][4];
  Mappe M[2][NL]; std::vector<float> prec, prec_c, t1, t2, B; Assi viste[2]; V3 pos[2]; double vaz_ = 0, vel_ = 0, vver_ = 0, vfuoco = .5, vpup = 4; Assi testa_vista; bool stabile = false; Assi prec_f; bool ho_prec = false; double tprec = 0;
  double disp = 0, disp_g = 0, conf_disp = 0, dist = 1.5, sdist = .3, nitido = 0, vb_az = 0, vb_el = 0, vmon_az = 0, vmon_el = 0; double sal[GS * GS], bx[GS * GS], by[GS * GS]; std::vector<Visto> visti; std::vector<Cosa> cose; double t = 0;
  float cort[OC_ANELLI * OC_SETTORI * OC_CANALI]; float rit[NI]; std::vector<float> W; int classe = -1; double fid = 0, col[3] = {1, 1, 1}, gang = 0, gver = 0, novita = 0, girarsi = 0;
  double sonno = 0, attiv = .5, nora = .3; int cammina = 0; V3 alto; double alto_f = 0, alto_t = 0; long nsac = 0, namm = 0, nmic = 0; double qbast = 0; double us[40]; double up[28];
  double U() { s += 0x9E3779B97F4A7C15ULL; unsigned long long z = s; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return ((z ^ (z >> 31)) >> 11) * (1.0 / 9007199254740992.0); }
  double Nn() { return sqrt(-2 * log(1 - U())) * cos(2 * PI * U()); }

  void gira_testa() { double c = cos(cy), s_ = sin(cy), d = cos(cp), e = sin(cp); V3 f = c * base.f + s_ * base.r, r = c * base.r - s_ * base.f; testa.r = r; testa.f = d * f + e * base.u; testa.u = d * base.u - e * f; }
  V3 sguardo() const { return mondo(testa, dir(az, el)); }
  // assi di un occhio (di Listing: niente torsione, la verticale resta quella della testa)
  Assi assi_occhio(const Assi& T, double a, double e) const { Assi A; A.f = mondo(T, dir(a, e)); A.r = vers(croce(A.f, T.u)); A.u = croce(A.r, A.f); return A; }

  // ---------------------------------------------------------------- dalle immagini alla retina
  void sfoca(float* I, int liv) {                                        // la lente: ogni punto si allarga quanto la sua distanza è fuori fuoco (la distanza serve solo a questo)
    double pix = CAMPO[liv] / N * G; float* A = &B[0]; float mx = 0; std::vector<float>& c = t2; double p = vpup * 1e-3;
    for (int i = 0; i < NN; i++) { double d = I[4 * i + 3] > .05f ? I[4 * i + 3] : 50; c[i] = (float)(p * fabs(1 / d - vfuoco) / 2 / pix); mx = std::max(mx, c[i]); } if (mx < .6f) return;
    std::vector<float> copia(c.begin(), c.begin() + NN);
    for (int k = 0; k < 3; k++) {
      std::vector<float> P(NN), S1(NN), S2(NN), S3(NN), T(NN); for (int i = 0; i < NN; i++) P[i] = I[4 * i + k]; sfuma(P.data(), S1.data(), T.data(), 1); if (mx > 1.5f) sfuma(P.data(), S2.data(), T.data(), 3); if (mx > 4) { sfuma(S2.data(), S3.data(), T.data(), 8); }
      for (int i = 0; i < NN; i++) { float r = copia[i], v; if (r < .5f) v = P[i]; else if (r < 1.5f) v = P[i] + (r - .5f) * (S1[i] - P[i]); else if (r < 4) v = S1[i] + (r - 1.5f) / 2.5f * (S2[i] - S1[i]); else v = S2[i] + std::min(1.f, (r - 4) / 6) * (S3[i] - S2[i]); I[4 * i + k] = v; }
    } (void)A;
  }
  // risposta di una cellula gangliare al contrasto: soglia, crescita, saturazione (Naka-Rushton)
  static float gangliare(float c, float soglia) { float a = fabsf(c) - soglia; if (a <= 0) return 0; float r = a / (a + .35f); return c > 0 ? 1.35f * r : -1.35f * r; }
  void retina(int e, int liv) {
    float* I = &im[(size_t)(e * NL + liv) * NN * 4]; sfoca(I, liv); Mappe& m = M[e][liv]; std::vector<float>&T = t1; static thread_local std::vector<float> L[4], Sf[4]; for (int c = 0; c < 4; c++) { L[c].resize(NN); Sf[c].resize(NN); }
    double pix = CAMPO[liv] / N, area = PI / 4 * vpup * vpup; float w[4]; (void)w;
    for (int i = 0; i < NN; i++) { const float* p = I + 4 * i; for (int c = 0; c < 3; c++) L[c][i] = LMS[c][0] * p[0] + LMS[c][1] * p[1] + LMS[c][2] * p[2]; L[3][i] = SCOT[0] * p[0] + SCOT[1] * p[1] + SCOT[2] * p[2]; }
    int rs = 3; for (int c = 0; c < 4; c++) sfuma(L[c].data(), Sf[c].data(), T.data(), rs);
    // adattamento: ogni zona della retina ha il suo livello di luce e il suo pigmento
    float bui[GR * GR][2]; for (int z = 0; z < GR * GR; z++) { bui[z][0] = (float)pow(10, S0_CONI + A_CONI * (1 - pig[e][z][0])) * 30; bui[z][1] = (float)pow(10, S0_BAST + A_BAST * (1 - pig[e][z][3])) * 30; }
    int zona[N]; for (int x = 0; x < N; x++) zona[x] = (int)lim(((x - N / 2 + .5) * pix / CAMPO[NL - 1] + .5) * GR, 0, GR - 1);
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
      int i = y * N + x, zz = zona[y] * GR + zona[x]; float gx = (x - N / 2 + .5f) * (float)pix, gy = (y - N / 2 + .5f) * (float)pix, ec = sqrtf(gx * gx + gy * gy); const float* ad = adat[e][zz];
      float Is = (Sf[0][i] + Sf[1][i]) * .5f, yc = (L[0][i] + L[1][i]) * .5f;
      float buio_c = bui[zz][0], cc = (yc - Is) / (Is + buio_c + .05f * (ad[0] + ad[1]) * .5f);
      // bastoncelli: niente nel centro della fovea, grossi, saturi alla luce del giorno, spenti finché manca il pigmento
      float br = 0, q = 0; if (ec > .6f) { float bs = Sf[3][i], bb = bui[zz][1]; q = 1 / (1 + ad[3] / 4) * bs / (bs + bb); br = (L[3][i] - bs) / (bs + bb); q = limf(q * limf((ec - .6f) / 3, 0, 1), 0, 1); }
      float qc = Is / (Is + buio_c); m.Y[i] = gangliare(limf(qc * cc + q * br, -3, 3), .008f);
      float l = L[0][i] / (ad[0] + .02f), mm = L[1][i] / (ad[1] + .02f), sS = L[2][i] / (ad[2] + .02f), so = l + mm + .02f; m.RG[i] = qc * gangliare((l - mm) / so * 4, .02f); m.BY[i] = qc * gangliare((2 * sS - l - mm) / (so + sS), .04f); m.loc[i] = yc;
    } (void)area;
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { int i = y * N + x, a = y * N + std::max(x - 1, 0), b = y * N + std::min(x + 1, N - 1), c = std::max(y - 1, 0) * N + x, d = std::min(y + 1, N - 1) * N + x; float k = 1 / (Sf[0][i] + Sf[1][i] + .02f); m.gx[i] = (L[0][b] + L[1][b] - L[0][a] - L[1][a]) * k; m.gy[i] = (L[0][d] + L[1][d] - L[0][c] - L[1][c]) * k; }
  }
  void adatta(double dt) {                                               // luce media, pigmenti, livelli locali, luce lenta (melanopsina)
    double Y = 0, scot = 0; const double mt = CAMPO[NL - 1] / GR; (void)mt; double pix = CAMPO[NL - 1] / N, area = PI / 4 * vpup * vpup; int n = 0;
    for (int e = 0; e < 2; e++) {
      const float* I = &im[(size_t)(e * NL + NL - 1) * NN * 4]; float z[GR * GR][4]; memset(z, 0, sizeof z);
      for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { const float* p = I + 4 * (y * N + x); float* q = z[(y * GR / N) * GR + x * GR / N]; float s_ = SCOT[0] * p[0] + SCOT[1] * p[1] + SCOT[2] * p[2]; for (int c = 0; c < 3; c++) q[c] += LMS[c][0] * p[0] + LMS[c][1] * p[1] + LMS[c][2] * p[2]; q[3] += s_; double gx = (x - N / 2 + .5) * pix, gy = (y - N / 2 + .5) * pix; if (gx * gx + gy * gy < 900) { Y += LUM[0] * p[0] + LUM[1] * p[1] + LUM[2] * p[2]; scot += s_; n++; } }
      const float k = (float)(GR * GR) / NN; float gl[4] = {0}; for (int i = 0; i < GR * GR; i++) for (int c = 0; c < 4; c++) { z[i][c] *= k; gl[c] += z[i][c] / (GR * GR); }
      for (int i = 0; i < GR * GR; i++) for (int c = 0; c < 4; c++) { double v = .5 * z[i][c] + .5 * gl[c], a = adat[e][i][c], tau = v > a ? .15 : 1.2; adat[e][i][c] = (float)(a + (v - a) * (1 - exp(-dt / tau)));       // alla luce ci si abitua in un attimo, al buio di più
        double E = z[i][c] * area, I0 = c < 3 ? I0_CONI : I0_BAST, tp = c < 3 ? T_CONI : T_BAST, p = pig[e][i][c], r = 1 / tp + E / (I0 * tp), eq = 1 / (1 + E / I0); pig[e][i][c] = (float)(eq + (p - eq) * exp(-r * dt)); }
    }
    Y /= n; scot /= n; lum += (Y - lum) * (1 - exp(-dt / .05)); tro = lum * area; double q[4] = {0}; for (int e = 0; e < 2; e++) for (int i = 0; i < GR * GR; i++) for (int c = 0; c < 4; c++) q[c] += pig[e][i][c] / (2 * GR * GR); for (int c = 0; c < 3; c++) pc[c] = q[c]; pr = q[3];
    double sc = S0_CONI + A_CONI * (1 - (pc[0] + pc[1]) / 2), sb = S0_BAST + A_BAST * (1 - pr); soglia = std::min(sc, sb); qbast = scot / (scot + 4) * 0 + 1 / (1 + scot / 4) * (sb < log10(scot + 1e-9) ? 1 : 0);
    double E = lum * PI, m_ = E / (E + 100); mel += (m_ - mel) * (1 - exp(-dt / 30.));       // luce lenta: metà effetto a circa 100 lux
  }
  // ---------------------------------------------------------------- profondità: quanto è spostata l'immagine di un occhio rispetto all'altro
  // spostamento (pixel) che fa combaciare la zona di sinistra con quella di destra: correlazione senza la media. Contano solo i punti della cosa guardata e del suo contorno, che è suo e non
  // dello sfondo: davanti a una sedia si confronta la sedia, non il muro che si vede fra le gambe
  double corrisponde(const Mappe& A, const Mappe& C, int cx, int cy_, int h, int D, double& conf, double centro_d = 0) {
    const int c0 = (int)lrint(centro_d), W_ = 2 * h; static float a[28 * 28], w[28 * 28], wa[28 * 28], b[28][28 + 2 * 48 + 2]; const int n = W_ * W_; conf = 0;
    {      // la cosa: ciò che è unito al centro e ha luce simile
      static unsigned char m[28 * 28]; static int coda[28 * 28]; memset(m, 0, n); auto Lc = [&](int x, int y) { return A.loc[(cy_ - h + y) * N + cx - h + x]; }; float L0 = 0; for (int y = -1; y <= 0; y++) for (int x = -1; x <= 0; x++) L0 += .25f * Lc(h + x, h + y); int q = 0, fine = 0; for (int y = -1; y <= 0; y++) for (int x = -1; x <= 0; x++) { int k = (h + y) * W_ + h + x; m[k] = 1; coda[fine++] = k; }
      while (q < fine) { int k = coda[q++], x = k % W_, y = k / W_; float Lk = Lc(x, y); const int v[4][2] = {{x - 1, y}, {x + 1, y}, {x, y - 1}, {x, y + 1}}; for (auto& z : v) { if (z[0] < 0 || z[1] < 0 || z[0] >= W_ || z[1] >= W_) continue; int k2 = z[1] * W_ + z[0]; if (m[k2]) continue; float L2 = Lc(z[0], z[1]); if (fabsf(L2 - Lk) > .06f * (L2 + Lk) + .002f || fabsf(L2 - L0) > .22f * (L2 + L0) + .004f) continue; m[k2] = 1; coda[fine++] = k2; } }
      if (fine < 10 || fine > .8 * n) for (int k = 0; k < n; k++) w[k] = 1; else for (int y = 0; y < W_; y++) for (int x = 0; x < W_; x++) { float u = .03f; for (int dy = -2; dy <= 2 && u < 1; dy++) for (int dx = -2; dx <= 2; dx++) { int X = x + dx, Y = y + dy; if (X >= 0 && Y >= 0 && X < W_ && Y < W_ && m[Y * W_ + X]) { u = 1; break; } } w[y * W_ + x] = u; } }
    double ma = 0, ea = 0, sw = 0; for (int y = 0; y < W_; y++) for (int x = 0; x < W_; x++) { int i = (cy_ - h + y) * N + cx - h + x, k = y * W_ + x; a[k] = A.Y[i] + .5f * A.RG[i]; ma += w[k] * a[k]; sw += w[k]; } ma /= sw; for (int i = 0; i < n; i++) { a[i] -= (float)ma; wa[i] = w[i] * a[i]; ea += wa[i] * a[i]; } if (ea / sw < 4e-4) return 0;
    for (int y = 0; y < W_; y++) for (int x = 0; x < W_ + 2 * D; x++) { int X = cx - h - D + c0 + x; X = std::min(std::max(X, 0), N - 1); int i = (cy_ - h + y) * N + X; b[y][x] = C.Y[i] + .5f * C.RG[i]; }
    double best = -2, v[2 * 48 + 1]; int kb = 0; for (int k = 0; k <= 2 * D; k++) { float ab = 0, bb = 0, sb = 0; for (int y = 0; y < W_; y++) { const float *p = wa + y * W_, *z = w + y * W_, *q = b[y] + k; for (int x = 0; x < W_; x++) { ab += p[x] * q[x]; float u = z[x] * q[x]; bb += u * q[x]; sb += u; } } double vb = bb - (double)sb * sb / sw, r = ab / sqrt(ea * (vb + .05 * ea)) - .002 * abs(k - D); v[k] = r; if (r > best) { best = r; kb = k; } }
    double sub = 0; if (kb > 0 && kb < 2 * D) { double x = v[kb - 1], y = v[kb], z = v[kb + 1], q = x - 2 * y + z; if (q < -1e-9) sub = lim(.5 * (x - z) / q, -.5, .5); } conf = lim(best, 0, 1); if (kb == 0 || kb == 2 * D) conf *= .5; return kb - D + c0 + sub;
  }
  void profondita() {                                                    // occhi 0 destro, 1 sinistro. Disparità alla fovea, dal campo largo a quello stretto
    double d = 0, cf = 0; bool preso = false;
    for (int liv = 2; liv >= 0; liv--) { double pix = CAMPO[liv] / N, c, x = corrisponde(M[1][liv], M[0][liv], N / 2, N / 2, liv == 2 ? 9 : 14, liv == 2 ? 20 : preso ? 14 : liv ? 48 : 40, c, preso ? lim(d / pix, -46, 46) : 0); if (c > (preso ? .5 : .6)) { d = x * pix; cf = c; preso = true; } }
    if (!preso) { double pix = CAMPO[3] / N, c, x = corrisponde(M[1][3], M[0][3], N / 2, N / 2, 14, 6, c); if (c > .6) { d = x * pix; cf = .5 * c; preso = true; } }      // niente da confrontare al centro (una finestra col cielo uniforme): si usa il campo largo, con meno fiducia
    disp_g = d; conf_disp = preso ? cf : 0; disp = d * 60;               // x > 0: nell'occhio destro la cosa sta più a destra che nel sinistro → più lontana del punto fissato
  }
  double distanza_a(double disparita_g) const { double v = vver_ - disparita_g * G; return v > .0008 ? IPD / (2 * tan(v / 2)) : 60; }
  // ---------------------------------------------------------------- salienza, sul campo largo e su quello medio
  // qualcosa è comparso o si è mosso all'improvviso: resta interessante per qualche decimo di secondo e accorcia la fissazione in corso (cattura dello sguardo: Theeuwes e altri 1998)
  V3 ev_d; double ev_f = 0, ev_t = -9, ev_base = 1; std::vector<float> camb;
  // che cosa è cambiato dall'immagine di prima sul campo largo, tolto lo spostamento che gli occhi e la testa hanno fatto da soli (la copia del comando motorio: Sommer e Wurtz 2002)
  void confronta() {
    const Mappe& m = M[0][NL - 1]; camb.assign(NN, 0); const double t60 = tan(CAMPO[NL - 1] / 2 * G); const Assi &A = viste[0], &P = prec_f;
    for (int y = 1; y < N - 1; y++) for (int x = 1; x < N - 1; x++) {
      double u = ((x + .5) / N * 2 - 1) * t60, w = ((y + .5) / N * 2 - 1) * t60; V3 d = A.f + u * A.r + w * A.u; double z = dot(d, P.f); if (z < .1) continue; double X = (dot(d, P.r) / z / t60 + 1) * N / 2, Y = (dot(d, P.u) / z / t60 + 1) * N / 2; int cx = (int)X, cy_ = (int)Y; if (cx < 1 || cy_ < 1 || cx >= N - 1 || cy_ >= N - 1) continue;
      float a = 1e9f, b = -1e9f, a2 = 9, b2 = -9; for (int v = -1; v <= 1; v++) for (int k = -1; k <= 1; k++) { int j = (cy_ + v) * N + cx + k; float q = prec[j], r = prec_c[j]; a = std::min(a, q); b = std::max(b, q); a2 = std::min(a2, r); b2 = std::max(b2, r); }
      float L = m.loc[y * N + x], q = L < a ? a : L > b ? b : L; float c = fabsf(L - q) / (L + q + .02f); float R = m.RG[y * N + x], c2 = R < a2 ? a2 - R : R > b2 ? R - b2 : 0; if (c > .1f) camb[y * N + x] = c; if (c2 > .1f) camb[y * N + x] = std::max(camb[y * N + x], .8f * c2); }
  }
  void evento(const double (*f)[4], int q) {
    double tot = 0, best = 0; int bx_ = 0, by_ = 0; for (int i = 0; i < GS * GS; i++) tot += f[i][3]; for (int y = 0; y < GS; y++) for (int x = 0; x < GS; x++) { double z = 0; for (int v = -1; v <= 1; v++) for (int u = -1; u <= 1; u++) if (x + u >= 0 && y + v >= 0 && x + u < GS && y + v < GS) z += f[(y + v) * GS + x + u][3]; if (z > best) { best = z; bx_ = x; by_ = y; } }
    double solito = ev_base; ev_base += (best - ev_base) * (best > ev_base ? .08 : .2);
    if (best < 4 || best < 3.5 * solito || best < .2 * tot || tfissa < .06) return;        // poca cosa, il tremolio solito dei bordi, oppure è cambiata tutta la scena (la luce)
    const Mappe& m = M[0][NL - 1]; double a = 0, sx = 0, sy = 0; for (int y = std::max(0, (by_ - 1) * q); y < std::min(N, (by_ + 2) * q); y++) for (int x = std::max(0, (bx_ - 1) * q); x < std::min(N, (bx_ + 2) * q); x++) { int i = y * N + x; double v = camb[i]; a += v; sx += v * x; sy += v * y; }
    double t60 = tan(CAMPO[NL - 1] / 2 * G), X = (sx / a + .5) / N * 2 - 1, Y = (sy / a + .5) / N * 2 - 1; V3 d = vers(viste[0].f + (X * t60) * viste[0].r + (Y * t60) * viste[0].u); if (acos(lim(dot(d, viste[0].f), -1, 1)) < 3 * G) return;
    ev_d = d; ev_f = fmin(1, best / 10); ev_t = t; if (stato == OS_FISSA) dura = fmin(dura, tfissa + .17 * exp(.2 * Nn()));
  }
  void salienza() {
    const Mappe& m = M[0][NL - 1]; const Mappe& mm = M[0][NL - 2]; static double f[GS * GS][4], w0[GS * GS]; memset(f, 0, sizeof f); memset(w0, 0, sizeof w0); memset(bx, 0, sizeof bx); memset(by, 0, sizeof by); const int q = N / GS;
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { int i = y * N + x, k = (y / q) * GS + x / q; double* z = f[k]; double c = fabsf(m.RG[i]) + fabsf(m.BY[i]), e = fabsf(m.Y[i]); z[0] += e; z[1] += c; z[2] += hypotf(m.gx[i], m.gy[i]); double v = c + .6 * e; v *= v; w0[k] += v; bx[k] += v * x; by[k] += v * y; }
    if (stabile) { for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) f[(y / q) * GS + x / q][3] += camb[y * N + x]; evento(f, q); }
    for (int y = 0; y < N; y += 2) for (int x = 0; x < N; x += 2) { double gx = (x - N / 2 + 1) * CAMPO[NL - 2] / N, gy = (y - N / 2 + 1) * CAMPO[NL - 2] / N; int zx = (int)((gx / CAMPO[NL - 1] + .5) * GS), zy = (int)((gy / CAMPO[NL - 1] + .5) * GS); f[zy * GS + zx][0] += .12 * fabsf(mm.Y[y * N + x]); }
    double mx[4] = {1e-6, 1e-6, 1e-6, .5}, md[4] = {0}; for (int i = 0; i < GS * GS; i++) for (int c = 0; c < 4; c++) { mx[c] = fmax(mx[c], f[i][c]); md[c] += f[i][c] / (GS * GS); }
    for (int i = 0; i < GS * GS; i++) { double v = 0; static const double w[4] = {1, 1.6, .4, 3}; for (int c = 0; c < 4; c++) { double z = f[i][c] / mx[c], u = 1 - md[c] / mx[c]; v += w[c] * z * z * u * u; } sal[i] = v; }       // una cosa sola che spicca conta più di tante uguali (Itti e Koch 1998)
    // il centro della cosa: baricentro del contrasto nelle zone vicine
    static double cx[GS * GS], cy_[GS * GS]; for (int y = 0; y < GS; y++) for (int x = 0; x < GS; x++) { double a = 1e-12, b = 0, c = 0; for (int v = -1; v <= 1; v++) for (int u = -1; u <= 1; u++) { int X = x + u, Y = y + v; if (X < 0 || Y < 0 || X >= GS || Y >= GS) continue; int k = Y * GS + X; a += w0[k]; b += bx[k]; c += by[k]; } int k = y * GS + x; bool ok = a > .02; cx[k] = ok ? b / a : (x + .5) * q; cy_[k] = ok ? c / a : (y + .5) * q; }
    memcpy(bx, cx, sizeof bx); memcpy(by, cy_, sizeof by);
  }
  bool scegli(V3& d) {                                                   // il collicolo superiore: vince la direzione più interessante, tolte quelle appena guardate
    double best = -1; V3 bd; double t60 = tan(CAMPO[NL - 1] / 2 * G);
    for (int i = 0; i < GS * GS; i++) { double x = (bx[i] + .5) / N * 2 - 1, y = (by[i] + .5) / N * 2 - 1; V3 v = vers(viste[0].f + (x * t60) * viste[0].r + (y * t60) * viste[0].u); double ec = acos(lim(dot(v, viste[0].f), -1, 1)) / G, s_ = sal[i] * exp(-ec / 40) * (ec < 3 ? .3 : 1);
      for (const Visto& w : visti) { double a = acos(lim(dot(w.d, v), -1, 1)) / G; s_ *= 1 - .9 * exp(-a * a / (2 * 5 * 5)) * exp(-(t - w.t) / 4); } s_ *= exp(.35 * Nn()); V3 l = locale(base, v); if (l.z < .1) continue; s_ *= exp(-fabs(atan2(l.x, l.z)) / 1.4); if (s_ > best) { best = s_; bd = v; } }
    // ciò che ricorda: le cose viste da tempo o poco conosciute la incuriosiscono
    for (const Cosa& c : cose) { V3 p = {c.p[0], c.p[1], c.p[2]}, v = vers(p - centro), l = locale(base, v); if (l.z < .2) continue; double eta = t - c.quando, s_ = .5 * (1 - exp(-eta / 40)) * (1 + 1.5 * (1 - c.fiducia)) * exp(.35 * Nn()); if (s_ > best) { best = s_; bd = v; } }
    if (t - ev_t < .8) { double s_ = 6 * ev_f * exp(-(t - ev_t) / .4) * exp(.35 * Nn()); if (s_ > best) { best = s_; bd = ev_d; ev_t = -9; } }
    if (alto_t > t && alto_f * 3 > best) { d = vers(alto - centro); return true; }
    if (best < .02) { double a = (U() - .5) * 60 * G, e = (U() - .6) * 25 * G; d = mondo(base, dir(a, e)); return true; }       // niente di interessante: si guarda intorno
    d = bd; return true;
  }
  // quanto è lontano ciò che sta in una direzione, prima di averlo guardato: se poggia per terra lo dice quanto è sotto l'orizzonte (Ooi, Wu e He 2001); altrimenti sembra lontano come ciò che gli sta intorno (Gogel 1965)
  double prima_stima(V3 d) const { double g = d.z < -.08 ? centro.z / -d.z : 60; return lim(std::min(g, 1.3 * intorno), .3, 9); }
  double intorno = 3;
  void verso(V3 d, double A_min = 0) {                                   // comincia una saccade verso d; se è lontana, la testa aiuta
    V3 l = locale(testa, d); double a, e; angoli(l, a, e); if (hypot(a - az, e - el) < A_min) return; V3 b = locale(base, d); double ba, be; angoli(b, ba, be);
    // la testa: oltre circa 15° fa gran parte della strada che manca, e dopo riporta gli occhi al centro
    double da = ba - cy, de = be - cp, L_ = 15 * G; if (fabs(da) > L_) mcy = lim(cy + .85 * (da - (da > 0 ? 1 : -1) * L_ * .5), -70 * G, 70 * G); if (fabs(de) > 12 * G) mcp = lim(cp + .7 * (de - (de > 0 ? 1 : -1) * 6 * G), -50 * G, 40 * G); girarsi = fabs(ba) > 75 * G ? ba / G : 0;
    a = lim(a, -45 * G, 45 * G); e = lim(e, -45 * G, 40 * G); double A = hypot(a - az, e - el) / G; stato = OS_SACCADE; st = 0; sd = (21 + 2.2 * A) * 1e-3; a0 = az; e0 = el; double g = 1 + .03 * Nn() - (A > 8 ? .06 : 0); a1 = az + g * (a - az) + .1 * G * Nn(); e1 = el + g * (e - el) + .1 * G * Nn();
    dist = prima_stima(d);                                                 // poi decide la stereopsi
    bers = d; vaz = vel = 0; nsac++; visti.push_back({d, t}); if (visti.size() > 12) visti.erase(visti.begin()); classe = -1; fid = 0; deciso = false; tfissa = 0;
  }
  // ---------------------------------------------------------------- la cosa guardata: dove finisce, di che colore è, quanto è grande
  void oggetto() {
    int liv = 1; double gg = 0; std::vector<unsigned char> seg(NN); std::vector<int> coda; double c0[3] = {0}, prof = distanza_a(disp_g); (void)prof;
    for (liv = 0; liv < NL; liv++) {
      const float* I = &im[(size_t)(1 * NL + liv) * NN * 4]; std::fill(seg.begin(), seg.end(), 0); coda.clear(); for (int c = 0; c < 3; c++) c0[c] = 0; int n0 = 0;
      for (int y = -3; y <= 3; y++) for (int x = -3; x <= 3; x++) { const float* p = I + 4 * ((N / 2 + y) * N + N / 2 + x); for (int c = 0; c < 3; c++) c0[c] += LMS[c][0] * p[0] + LMS[c][1] * p[1] + LMS[c][2] * p[2]; n0++; } for (int c = 0; c < 3; c++) c0[c] /= n0;
      double Y0 = c0[0] + c0[1] + 1e-4, r0 = c0[0] / Y0, b0 = c0[2] / Y0; coda.push_back(N / 2 * N + N / 2); seg[coda[0]] = 1; size_t h = 0; int bordo = 0;
      while (h < coda.size()) { int i = coda[h++], x = i % N, y = i / N; if (x == 0 || y == 0 || x == N - 1 || y == N - 1) { bordo++; continue; } const int v[4] = {i - 1, i + 1, i - N, i + N}; const float* p = I + 4 * i; double Yp = 0; for (int c = 0; c < 2; c++) Yp += LMS[c][0] * p[0] + LMS[c][1] * p[1] + LMS[c][2] * p[2];
        for (int j : v) if (!seg[j]) { const float* q = I + 4 * j; double l[3]; for (int c = 0; c < 3; c++) l[c] = LMS[c][0] * q[0] + LMS[c][1] * q[1] + LMS[c][2] * q[2]; double Y = l[0] + l[1] + 1e-4; if (fabs(l[0] / Y - r0) < .012 && fabs(l[2] / Y - b0) < .06 && Y / Yp > .72 && Y / Yp < 1.4 && Y / Y0 > .25 && Y / Y0 < 4) { seg[j] = 1; coda.push_back(j); } } }
      if (bordo < 6 && coda.size() > 40) break;
    }
    bool chiusa = liv < NL; if (!chiusa) { gang = 99; gver = 2 * dist; ha_centro = false; ritaglia(dist); riconosci(); return; }
    double pix = CAMPO[liv] / N; size_t n = coda.size(); double mx = 0, my = 0; int x0 = N, x1 = 0, y0 = N, y1 = 0; for (int i : coda) { int x = i % N, y = i / N; mx += x; my += y; x0 = std::min(x0, x); x1 = std::max(x1, x); y0 = std::min(y0, y); y1 = std::max(y1, y); } mx /= n; my /= n; gg = (std::max(x1 - x0, y1 - y0) + 1) * pix;
    gang = gg; gver = 2 * dist * tan(gg * G / 2); narea = n * pix * pix; for (int c = 0; c < 3; c++) col[c] = c0[c] / (.5 * (adat[1][GR * GR / 2 + GR / 2][c] + Aad[c]) + .01);
    V3 cc = vers(viste[1].f + (tan((.5 * (x0 + x1) + .5 - N / 2) * pix * G)) * viste[1].r + (tan((.5 * (y0 + y1) + .5 - N / 2) * pix * G)) * viste[1].u); (void)mx; (void)my; centroide = cc; ha_centro = gg < 15;
    ritaglia(dist); riconosci();
  }
  double narea = 0, parea = 0; int fermo_n = 0, corretta = 0;
  // ciò che va alla rete che riconosce (via ventrale): due finestre a grandezza vera attorno al punto guardato, 28 cm e 1,1 m, prese dal campo più adatto. La distanza dice quanto è grande ciò che si vede (costanza di grandezza)
  void ritaglia(double D) {
    static const double LATO[2] = {.28, 1.1}; float* o = rit; double a[3]; for (int c = 0; c < 3; c++) a[c] = Aad[c] + .01;
    for (int w = 0; w < 2; w++) { double gr = 2 * atan(LATO[w] / 2 / D) / G; int l = 0; while (l < NL - 1 && CAMPO[l] < gr) l++; const float* I = &im[(size_t)(1 * NL + l) * NN * 4]; double q = gr / CAMPO[l] * N / LR; int k = std::max(1, std::min(4, (int)ceil(q)));
      for (int y = 0; y < LR; y++) for (int x = 0; x < LR; x++) { double s_[3] = {0}; for (int b = 0; b < k; b++) for (int h = 0; h < k; h++) { int X = (int)floor(N / 2 + (x + (h + .5) / k - LR / 2) * q), Y = (int)floor(N / 2 + (y + (b + .5) / k - LR / 2) * q); X = std::min(std::max(X, 0), N - 1); Y = std::min(std::max(Y, 0), N - 1); const float* p = I + 4 * (Y * N + X); for (int c = 0; c < 3; c++) s_[c] += LMS[c][0] * p[0] + LMS[c][1] * p[1] + LMS[c][2] * p[2]; }
        double L_ = s_[0] / (k * k) / a[0], m = s_[1] / (k * k) / a[1], S = s_[2] / (k * k) / a[2]; *o++ = (float)lim(.5 * log(L_ + m + .02), -2, 2); *o++ = (float)lim(8 * (L_ - m) / (L_ + m + .02), -2, 2); *o++ = (float)lim(1.5 * (2 * S - L_ - m) / (L_ + m + S + .02), -2, 2); } }
    V3 d = viste[1].f; *o++ = (float)log(D + .1); *o++ = (float)(centro.z + D * d.z); *o++ = (float)d.z; *o++ = (float)log(CAMPO[NL - 1]) * 0; *o++ = 0; *o++ = 0;
  }
  V3 centroide; bool ha_centro = false;
  void riconosci() {                                                     // una piccola rete, allenata su stanze disegnate a caso
    if (W.empty()) return; const int H1 = 96, H2 = 48; if ((int)W.size() != 2 * NI + NI * H1 + H1 + H1 * H2 + H2 + H2 * OC_CLASSI + OC_CLASSI) return; const float *mu = &W[0], *sg = mu + NI, *w1 = sg + NI, *b1 = w1 + NI * H1, *w2 = b1 + H1, *b2 = w2 + H1 * H2, *w3 = b2 + H2, *b3 = w3 + H2 * OC_CLASSI; float a[H1], b[H2], c[OC_CLASSI];
    for (int j = 0; j < H1; j++) a[j] = b1[j]; for (int i = 0; i < NI; i++) { float v = std::min(6.f, std::max(-6.f, (rit[i] - mu[i]) * sg[i])); const float* w = w1 + i * H1; for (int j = 0; j < H1; j++) a[j] += v * w[j]; } for (int j = 0; j < H1; j++) a[j] = a[j] > 0 ? a[j] : 0;
    for (int j = 0; j < H2; j++) b[j] = b2[j]; for (int i = 0; i < H1; i++) for (int j = 0; j < H2; j++) b[j] += a[i] * w2[i * H2 + j]; for (int j = 0; j < H2; j++) b[j] = b[j] > 0 ? b[j] : 0;
    for (int j = 0; j < OC_CLASSI; j++) c[j] = b3[j]; for (int i = 0; i < H2; i++) for (int j = 0; j < OC_CLASSI; j++) c[j] += b[i] * w3[i * OC_CLASSI + j]; float mx = c[0]; for (float x : c) mx = std::max(mx, x); double z = 0; for (float& x : c) z += x = expf(x - mx); int k = 0; for (int j = 0; j < OC_CLASSI; j++) if (c[j] > c[k]) k = j; double f = c[k] / z;
    if (k == classe) fid = 1 - (1 - fid) * (1 - .6 * f); else if (f > fid) { classe = k; fid = f * .8; } else fid *= .8;
  }
  void ricorda() {                                                       // il ricordo di che cosa c'è e dove (corteccia parietale e ippocampo)
    if (classe < 0 || classe >= OC_CLASSI - 1 || fid < .75 || tfissa < .15 || conf_disp < .5 || fabs(log(distanza_a(disp_g) / dist)) > .12) return;      // si ricorda solo ciò di cui la distanza si è assestata
    V3 d = sguardo(), p = centro + dist * d; Cosa* c = 0; double md = 1e9; for (Cosa& k : cose) if (k.classe == classe) { double z = hypot(hypot(k.p[0] - p.x, k.p[1] - p.y), k.p[2] - p.z); if (z < md) { md = z; c = &k; } }
    double rag = fmax(.35, .25 * dist); if (!c || (md > rag && md > 1.2)) { cose.push_back(Cosa()); c = &cose.back(); c->classe = classe; c->p[0] = p.x; c->p[1] = p.y; c->p[2] = p.z; c->g = gver; for (int i = 0; i < 3; i++) c->col[i] = col[i]; c->fiducia = 0; novita = 1; if (cose.size() > OC_OGG) { size_t v = 0; for (size_t i = 1; i < cose.size(); i++) if (cose[i].quando < cose[v].quando) v = i; cose.erase(cose.begin() + v); c = 0; } if (!c) return; }
    double w = md > rag ? 1 : .3; c->p[0] += w * (p.x - c->p[0]); c->p[1] += w * (p.y - c->p[1]); c->p[2] += w * (p.z - c->p[2]); c->g += .3 * (gver - c->g); for (int i = 0; i < 3; i++) c->col[i] += .3 * (col[i] - c->col[i]); c->quando = t; c->fiducia += .3 * (fid - c->fiducia); c->volte++;
  }
  // ---------------------------------------------------------------- la mappa a stella della corteccia visiva: fitta al centro, larga ai lati
  void corteccia() {
    static std::vector<int> cella[NL]; static double pesi_c[OC_ANELLI * OC_SETTORI]; static bool fatto = false;
    if (!fatto) { for (int l = 0; l < NL; l++) { cella[l].assign(NN, -1); double pix = CAMPO[l] / N; for (int i = 0; i < NN; i++) { double x = (i % N - N / 2 + .5) * pix, y = (i / N - N / 2 + .5) * pix, r = sqrt(x * x + y * y); if (l && r < CAMPO[l - 1] / 2 * .98) continue; if (r > CAMPO[l] / 2 * (l == NL - 1 ? 1 : 1)) continue; double k = log(1 + r / 1.) / log(1 + 50.) * OC_ANELLI; int a = (int)k; if (a >= OC_ANELLI) continue; int s_ = (int)((atan2(y, x) / (2 * PI) + .5) * OC_SETTORI); cella[l][i] = a * OC_SETTORI + std::min(s_, OC_SETTORI - 1); } } fatto = true; }
    memset(cort, 0, sizeof cort); memset(pesi_c, 0, sizeof pesi_c); const int C = OC_CANALI;
    for (int e = 0; e < 2; e++) for (int l = 0; l < NL; l++) { const Mappe& m = M[e][l]; for (int i = 0; i < NN; i++) { int k = cella[l][i]; if (k < 0) continue; pesi_c[k]++; float* o = cort + k * C; float y = m.Y[i], r = m.RG[i], b = m.BY[i]; if (y > 0) o[0] += y; else o[1] -= y; if (r > 0) o[2] += r; else o[3] -= r; if (b > 0) o[4] += b; else o[5] -= b; float gx = m.gx[i], gy = m.gy[i], g = hypotf(gx, gy); if (g > .02f) { float a = atan2f(gy, gx) / (float)PI * 4; if (a < 0) a += 4; int q = (int)a; float f = a - q; g = g / (g + .3f); o[6 + (q & 3)] += g * (1 - f); o[6 + ((q + 1) & 3)] += g * f; } if (l == NL - 1 && e == 0 && stabile) o[10] += camb[i]; } }
    for (int k = 0; k < OC_ANELLI * OC_SETTORI; k++) if (pesi_c[k] > 0) for (int c = 0; c < C; c++) cort[k * C + c] = (float)(cort[k * C + c] / pesi_c[k]);
    if (stato == OS_SACCADE) for (float& x : cort) x *= .3f;              // durante la saccade si vede poco
    if (pal < .5) for (float& x : cort) x *= (float)(pal * 2);
  }
  void guarda(double dt) {
    for (int c = 0; c < 3; c++) { double a = 0; for (int e = 0; e < 2; e++) for (int i = 0; i < GR * GR; i++) a += adat[e][i][c] / (2 * GR * GR); Aad[c] = a; }
    if (pal > .3) { adatta(dt); for (int e = 0; e < 2; e++) for (int l = 0; l < NL; l++) retina(e, l); }
    stabile = ho_prec && acos(lim(dot(viste[0].f, prec_f.f), -1, 1)) < 4 * G && !cammina; if (stabile) confronta();
    if (stato != OS_SACCADE && pal > .7) {
      profondita(); double nd = distanza_a(conf_disp > 0 ? disp_g : 0);
      // la distanza: disparità e convergenza da vicino; se la cosa poggia per terra, conta anche quanto è sotto l'orizzonte (Ooi, Wu e He 2001)
      double sv = nd * nd / IPD * (6. / 60 * G) + .01 * nd; if (conf_disp > .3) { double w = dt / .07; w = w > 1 ? 1 : w; dist = exp(log(dist) + w * (log(nd) - log(dist))); sdist = sv; if (conf_disp > .5) intorno = exp(log(intorno) + std::min(1., dt / 1.5) * (log(dist) - log(intorno))); }
      else { double q = prima_stima(sguardo()); dist = exp(log(dist) + std::min(1., dt / .2) * (log(q) - log(dist))); sdist = .35 * dist; }      // una superficie liscia: niente da confrontare fra i due occhi
      salienza(); oggetto(); if (tfissa > .12) ricorda(); insegui(dt);
    }
    corteccia(); prec = M[0][NL - 1].loc; prec_c = M[0][NL - 1].RG; prec_f = viste[0]; ho_prec = pal > .7;
  }
  double pcx = 0, pcy = 0; bool pc_ok = false;
  void insegui(double dt) {                                              // la cosa si muove? la velocità sulla retina più quella dell'occhio (l'eco del comando motorio)
    bool stessa = ha_centro && parea > 0 && narea / parea > .75 && narea / parea < 1.33; parea = ha_centro ? narea : 0; if (!stessa) { vb_az = vb_el = vmon_az = vmon_el = 0; pc_ok = false; fermo_n = 0; if (stato == OS_INSEGUE) stato = OS_FISSA; if (!ha_centro) return; }
    double a = atan2(centroide.x, -centroide.y), e = asin(lim(centroide.z, -1, 1)); double va = 0, ve = 0; if (pc_ok && stessa) { va = angolo(a - pcx0) / dt; ve = (e - pcy0) / dt; if (hypot(va, ve) < 80 * G) { vmon_az += .5 * (va - vmon_az); vmon_el += .5 * (ve - vmon_el); } } pcx = pcx0 = a; pcy = pcy0 = e; pc_ok = true;
    double v = hypot(vmon_az, vmon_el) / G; fermo_n = v > 1.5 ? fermo_n + 1 : 0; if (fermo_n >= 3 && stato == OS_FISSA && tfissa > .1) stato = OS_INSEGUE; if (stato == OS_INSEGUE && v < .7) stato = OS_FISSA; vb_az = vmon_az; vb_el = vmon_el;
    // se la saccade è atterrata di lato, una seconda più piccola porta la fovea al centro
    if (stato == OS_FISSA && !corretta && tfissa > .1 && !fermi) { double er = acos(lim(dot(centroide, sguardo()), -1, 1)) / G; if (er > .6 && er < 6 && gang < 12) { double t0 = tfissa; verso(centroide); if (!visti.empty()) visti.pop_back(); corretta = 2; (void)t0; } }
  }
  double pcx0 = 0, pcy0 = 0;
  // ---------------------------------------------------------------- muscoli degli occhi, palpebre, pupilla, cristallino, collo: 200 volte al secondo
  void muscoli(double dt) {
    t += dt; tfissa += dt; onda += dt;
    // collo (movimento del disegno: il corpo fisico non ha articolazioni nel collo) e riflesso vestibolo-oculare
    V3 g0 = sguardo(); double w = 7, aa = w * w * (mcy - cy) - 2 * w * vcy, ab = w * w * (mcp - cp) - 2 * w * vcp; vcy = lim(vcy + aa * dt, -5, 5); vcp = lim(vcp + ab * dt, -4, 4); cy += vcy * dt; cp += vcp * dt; gira_testa();
    if (stato != OS_SACCADE) { V3 l = locale(testa, g0); double a, e; angoli(l, a, e); const double gv = .97; az += gv * (a - az); el += gv * (e - el); }
    if (stato == OS_SACCADE) { st += dt; double u = lim(st / sd, 0, 1), q = u * u * u * (10 - 15 * u + 6 * u * u); if (dt > 0) { double ra, re; angoli(locale(testa, bers), ra, re); (void)ra; (void)re; } az = a0 + q * (a1 - a0); el = e0 + q * (e1 - e0); if (u >= 1) { stato = OS_FISSA; tfissa = 0; dura = lim(.33 * exp(.35 * Nn()), .12, 1.5) * (cammina ? .9 : 1); micro = .25 + .5 * U(); pc_ok = false; corretta = corretta == 2 ? 1 : 0; } }
    else {
      if (stato == OS_INSEGUE) { V3 g = sguardo(); double a = atan2(g.x, -g.y), e = asin(lim(g.z, -1, 1)), ca = pcx + vb_az * .05, ce = pcy + vb_el * .05, va = .9 * vb_az + 4 * angolo(ca - a), ve = .9 * vb_el + 4 * (ce - e); double v = hypot(va, ve) / G; if (v > 40) { va *= 40 / v; ve *= 40 / v; } a += va * dt; e += ve * dt; V3 n = {cos(e) * sin(a), -cos(e) * cos(a), sin(e)}; angoli(locale(testa, n), az, el); V3 b = locale(base, n); double ba, be; angoli(b, ba, be); if (fabs(ba - cy) > 12 * G) mcy = lim(ba, -70 * G, 70 * G); if (fabs(be - cp) > 12 * G) mcp = lim(be, -50 * G, 40 * G); pcx += vb_az * dt; pcy += vb_el * dt; }
      else if (!fermi) {
        double k = .12 * G * sqrt(dt); az += k * Nn(); el += k * Nn();     // la deriva lenta della fissazione
        if (ha_centro && tfissa > .15 && fabs(gang) < 6) { V3 l = locale(testa, centroide); double a, e; angoli(l, a, e); double er = hypot(a - az, e - el); if (er < 3 * G) { az += .8 * (a - az) * dt; el += .8 * (e - el) * dt; } }
        micro -= dt; if (micro <= 0) { double a = .25 * G * exp(.5 * Nn()), b = 2 * PI * U(); double ca = 0, ce = 0; if (ha_centro) { V3 l = locale(testa, centroide); double x, y; angoli(l, x, y); if (hypot(x - az, y - el) < 1.5 * G) { ca = .7 * (x - az); ce = .7 * (y - el); } } a0 = az; e0 = el; a1 = az + ca + .5 * a * cos(b); e1 = el + ce + .5 * a * sin(b); double A = hypot(a1 - a0, e1 - e0) / G; if (A > .02) { az = a1; el = e1; nmic++; } micro = .35 + -.55 * log(1 - U()); }
        if (fabs(az) > 12 * G && tfissa > .15) mcy = lim(cy + az, -70 * G, 70 * G); if (fabs(el) > 14 * G && tfissa > .15) mcp = lim(cp + .8 * el, -50 * G, 40 * G);
      }
      // quando lo sguardo ha finito qui, si decide dove andare (accumulo fino alla soglia, tempi come LATER: Carpenter 1995)
      if (!fermi && pal > .7 && tfissa > dura && (stato == OS_FISSA || tfissa > 2.5)) { V3 d; if (scegli(d)) verso(d, 1 * G); if (stato != OS_SACCADE) dura = tfissa + .2; }
      if (alto_t > t && !fermi) { V3 d = vers(alto - centro); if (acos(lim(dot(d, sguardo()), -1, 1)) > 3 * G && tfissa > .2 && alto_f > .6) verso(d, 1 * G); }
    }
    az = lim(az, -45 * G, 45 * G); el = lim(el, -45 * G, 40 * G);
    // convergenza: segue la disparità alla fovea e la distanza stimata (circa 160 ms di ritardo stanno già nel giro delle immagini)
    mver = lim(2 * atan(IPD / 2 / lim(dist, .12, 60)), 0, 28 * G); double av = 1 / .16 / .16 * (mver - ver) - 2 / .16 * vver; vver += av * dt; ver = lim(ver + vver * dt, 0, 30 * G);
    // cristallino: segue la convergenza, con 0,3 s di ritardo e un po' di pigrizia; da vicino la pupilla si stringe
    fuoco_rit[fi = (fi + 1) % 80] = 1 / lim(ver > .001 ? IPD / 2 / tan(ver / 2) : 60, .1, 60); double vf = fuoco_rit[(fi + 80 - 59) % 80]; mfuoco = lim(.3 + .9 * (vf - .3) + .1 * sin(onda * 2 * PI * .5) * .3, .05, 10); fuoco += (mfuoco - fuoco) * dt / .25;
    // pupilla: luce di 0,24 s fa, si stringe in fretta e si riapre piano; si allarga con l'attenzione
    luce_rit[li = (li + 1) % 60] = lum * (pal > .5 ? 1 : .15); double Lr = luce_rit[(li + 60 - 48) % 60]; mpup = lim(pupilla_ferma(Lr, PI * 900, 25, 1) + .5 * (nora - .3) + .3 * (attiv - .5) - .12 * fmax(0, vf - 1) - .4 * sonno, 1.8, 8) + .08 * sin(onda * 1.3) + .05 * sin(onda * 3.1 + 1); double tp = mpup < pup ? .28 : 1.1; pup += lim((mpup - pup) / tp, -5.5, 1.6) * dt;
    // palpebre: circa 17 ammiccamenti al minuto (Bentivoglio 1997), chiudere 75 ms, riaprire 150 ms; col sonno si abbassano
    double aperte = lim(1 - .75 * fmax(0, sonno - .6) / .4, 0, 1); prossimo -= dt; if (fermi) prossimo = 9; if (prossimo <= 0 && !chiudi) { chiudi = 1; tpal = 0; namm++; prossimo = lim(3.5 * exp(.6 * Nn() - .18), .6, 14); }
    if (chiudi) { tpal += dt; if (tpal < .075) pal = aperte * (1 - tpal / .075); else if (tpal < .1) pal = 0; else if (tpal < .25) pal = aperte * (tpal - .1) / .15; else { pal = aperte; chiudi = 0; } } else pal = aperte;
    novita *= exp(-dt / 5);
  }
};
extern "C" {
const double* oc_campi(void) { return CAMPO; }
Occhi* oc_crea(unsigned seme) {
  Occhi* o = new Occhi(); o->s = seme * 7919ULL + 11; o->im.assign((size_t)2 * NL * NN * 4, 0); o->prec.assign(NN, 0); o->prec_c.assign(NN, 0); o->t1.assign(NN, 0); o->t2.assign(NN, 0); o->B.assign(NN, 0); for (int e = 0; e < 2; e++) for (int l = 0; l < NL; l++) for (auto* v : {&o->M[e][l].Y, &o->M[e][l].C, &o->M[e][l].RG, &o->M[e][l].BY, &o->M[e][l].gx, &o->M[e][l].gy, &o->M[e][l].loc}) v->assign(NN, 0);
  for (int e = 0; e < 2; e++) for (int i = 0; i < GR * GR; i++) for (int c = 0; c < 4; c++) { o->adat[e][i][c] = 30; o->pig[e][i][c] = c < 3 ? .98f : .6f; } for (double& x : o->luce_rit) x = 50; for (double& x : o->fuoco_rit) x = .6; memset(o->cort, 0, sizeof o->cort); memset(o->rit, 0, sizeof o->rit); memset(o->sal, 0, sizeof o->sal);
  o->base.r = {-1, 0, 0}; o->base.u = {0, 0, 1}; o->base.f = {0, -1, 0}; o->centro = {0, 0, 1.5}; o->ver = 2 * atan(IPD / 2 / 1.5); o->gira_testa(); return o;
}
void oc_libera(Occhi* o) { delete o; }
float* oc_immagini(Occhi* o) { return o->im.data(); }
void oc_testa(Occhi* o, const double* R, const double* p) {       // il corpo ha mosso la testa: gli occhi compensano (riflesso vestibolo-oculare, guadagno 0,97)
  V3 g = o->sguardo(); o->base.r = {R[0], R[1], R[2]}; o->base.u = {R[3], R[4], R[5]}; o->base.f = {R[6], R[7], R[8]}; V3 c = {p[0], p[1], p[2]}, dc = c - o->centro; o->centro = c; o->gira_testa();
  if (o->stato != OS_SACCADE && lung(dc) < .2) { V3 q = vers(o->dist * g - dc); double a, e; angoli(locale(o->testa, q), a, e); o->az += .97 * (a - o->az); o->el += .97 * (e - o->el); }
}
const double* oc_prepara(Occhi* o) {
  o->testa_vista = o->testa; o->vver_ = o->ver; o->vfuoco = o->fuoco; o->vpup = o->pup; double* u = o->up;
  for (int e = 0; e < 2; e++) { double a = o->az + (e ? 1 : -1) * o->ver / 2; Assi A = o->assi_occhio(o->testa, a, o->el); o->viste[e] = A; V3 p = o->centro + ((e ? -1 : 1) * IPD / 2) * o->testa.r; o->pos[e] = p; double v[12] = {p.x, p.y, p.z, A.r.x, A.r.y, A.r.z, A.u.x, A.u.y, A.u.z, A.f.x, A.f.y, A.f.z}; memcpy(u + 12 * e, v, sizeof v); }
  u[24] = o->pup; u[25] = o->fuoco; u[26] = o->pal; u[27] = o->cy; return u;
}
void oc_passo(Occhi* o, double dt, int nuove) {
  if (nuove) { unsigned* w = (unsigned*)oc_immagini(o); for (size_t i = 0; i < (size_t)2 * NL * NN * 4; i++) if ((w[i] & 0x80000000u) || (w[i] & 0x7fffffffu) >= 0x49742400u) w[i] = 0; o->guarda(dt); }      // un punto disegnato male (non un numero, negativo, oltre un milione di cd/m²) diventa buio
  int n = std::max(1, (int)lrint(dt / .005)); for (int i = 0; i < n; i++) o->muscoli(dt / n); }
void oc_corpo(Occhi* o, double sonno, double att, double nora, int cam) { o->sonno = lim(sonno, 0, 1); o->attiv = lim(att, 0, 1); o->nora = lim(nora, 0, 1); o->cammina = cam; }
void oc_guarda(Occhi* o, const double* p, double f, double s) { o->alto = {p[0], p[1], p[2]}; o->alto_f = f; o->alto_t = o->t + s; }
void oc_ferma(Occhi* o, int si) { o->fermi = si; }
const double* oc_stato(Occhi* o) {
  V3 d = o->sguardo(), p = o->centro + o->dist * d; double v[36] = {(double)o->stato, o->az / G, o->el / G, o->ver / G, o->pup, o->fuoco, o->pal, o->cy / G, o->cp / G, p.x, p.y, p.z, o->dist, o->sdist, o->lum, o->tro, (o->pc[0] + o->pc[1]) / 2, o->pr, o->soglia, o->mel, (double)o->nsac, (double)o->namm, o->disp, hypot(o->vb_az, o->vb_el) / G, (double)o->classe, o->fid, o->col[0], o->col[1], o->col[2], o->gang, o->gver, o->novita, o->girarsi, (double)o->nmic, o->qbast, o->conf_disp};
  memcpy(o->us, v, sizeof v); return o->us;
}
const float* oc_corteccia(Occhi* o) { return o->cort; }
int oc_oggetti(Occhi* o, double* v) { int n = 0; for (const Cosa& c : o->cose) { double u[10] = {(double)c.classe, c.p[0], c.p[1], c.p[2], c.g, c.col[0], c.col[1], c.col[2], o->t - c.quando, c.fiducia}; memcpy(v + 10 * n++, u, sizeof u); } return n; }
void oc_pesi(Occhi* o, const float* w, int n) { o->W.assign(w, w + n); }
void oc_ritaglia(Occhi* o, double D, double altezza, double dz) { for (int c = 0; c < 3; c++) { double a = 0; const float* I = &o->im[(size_t)(1 * NL + NL - 1) * NN * 4]; for (int i = 0; i < NN; i++) a += LMS[c][0] * I[4 * i] + LMS[c][1] * I[4 * i + 1] + LMS[c][2] * I[4 * i + 2]; o->Aad[c] = a / NN; } o->ritaglia(D); float* e = o->rit + NI - 6; e[1] = (float)altezza; e[2] = (float)dz; }
const float* oc_ritaglio(Occhi* o, int* n) { if (n) *n = NI; return o->rit; }
void oc_dimentica(Occhi* o) { o->cose.clear(); o->visti.clear(); }
double oc_prova_pupilla(double L, double gradi, double eta, int due) { return pupilla_ferma(L, PI / 4 * gradi * gradi, eta, due); }
void oc_prova_buio(double bc, double bb, double minuti, double* s) { double t = 60 * minuti; s[0] = S0_CONI + A_CONI * bc * exp(-t / T_CONI); s[1] = S0_BAST + A_BAST * bb * exp(-t / T_BAST); }
// una cellula gangliare «nana» a una certa eccentricità davanti a un reticolo: centro largo quanto la distanza fra vicine, contorno 6 volte più largo, ottica dell'occhio
double oc_prova_risposta(Occhi* o, double ecc, double f, double c, double L) { (void)o; double s = passo_gangliari(ecc), sc = .5 * s, ss = 6 * sc, D = pupilla_ferma(L, PI * 900, 25, 1), ott = exp(-pow(f / (30. * 3 / (D < 3 ? 3 : D)), 1.1) * .9), g = exp(-2 * PI * PI * sc * sc * f * f) - .9 * exp(-2 * PI * PI * ss * ss * f * f), nyq = 1 / (s * sqrt(3.)); return f > nyq ? 0 : c * fabs(g) * ott * L / (L + .08); }
}
