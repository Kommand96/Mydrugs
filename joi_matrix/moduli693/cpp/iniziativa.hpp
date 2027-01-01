// Joi 6.9.3 — iniziativa.hpp: quando Joi prende l'iniziativa. L'agente CTCS-HRRL (ctcs.hpp) tiene in equilibrio quattro cose interne; una domanda e un pensiero sono «azioni» come mangiare o riposare. GPL-3.0.
//   interne (set point 0): curiosita' rimasta, invadenza, pensieri non detti, distanza dalla persona.   esterne: la persona ha fatto una domanda; e' triste; quanto scrive; quanto risponde di solito; turni dall'ultima iniziativa; pertinenza.
//   azioni: 0 rispondi e basta; 1 rispondi e fai una domanda; 2 rispondi e racconta un pensiero.
// Addestrato su persone simulate (questa stessa dinamica); nella pagina continua a imparare da come risponde la persona vera.
#pragma once
#include "ctcs.hpp"
namespace joi {
struct Segnali { bool domanda = false, triste = false; float lung = .4f; int risposta = 0; float pertinenza = 0, novita = .5f; bool pensiero = false; };   // risposta: 1 ha risposto, -1 ha ignorato, -2 non vuole, 0 non c'era iniziativa
struct Iniziativa {
  static constexpr int NO = 4, NE = 6, NZ = 10, NA = 3; float z[NZ]; int ultima = 0;
  Iniziativa() { azzera(); } void azzera() { static const float I[NZ] = {.3f, 0, 0, .3f, 0, 0, .4f, .6f, .5f, 0}; std::memcpy(z, I, sizeof z); ultima = 0; }
  /** dopo il messaggio della persona: effetti dell'azione precedente e segnali nuovi */
  void passo(const Segnali& s) {
    float imp = 1; z[1] *= .75f; if (ultima == 1) { z[1] += s.risposta == 1 ? .25f : s.risposta == -2 ? 1.1f : .65f; if (s.risposta == 1) { z[0] *= .35f; z[3] *= .7f; imp = 0; } else z[3] += .12f; } else if (ultima == 2) { z[1] += s.risposta == 1 ? .2f : .55f; z[2] = 0; if (s.risposta == 1) z[3] *= .7f; else z[3] += .1f; }
    if (ultima && s.triste) z[1] += .3f; if (imp > 0) z[0] += (.05f + .12f * s.novita) * (1 - std::min(1.f, z[0])); if (s.pensiero && ultima != 2) z[2] += z[2] > 0 ? .08f * (1 - std::min(1.f, z[2])) : .45f; if (!s.pensiero) z[2] = 0;
    z[3] = .92f * z[3] + .08f * (1 - s.lung); if (ultima) { z[7] += .3f * ((s.risposta == 1) - z[7]); z[8] = 0; } else z[8] = std::min(1.f, z[8] + .1f); z[4] = s.domanda; z[5] = s.triste; z[6] = s.lung; z[9] = s.pertinenza; for (int i = 0; i < NO; i++) z[i] = std::min(1.6f, z[i]);
  }
};
/** persona simulata (pertinenza 5 % e novita' da .3 a 1: misurate su 1867 frasi vere di Multi-Session Chat, prove/segnali693.js): quanto risponde, quanto scrive, quante domande fa, quanto spesso e' triste */
struct Persona { float risp, lung, dom, tri; Caso* c; bool triste = false;
  Persona(Caso& k, bool dura = false) : c(&k) { risp = dura ? .05f + .9f * k.u() : .15f + .8f * k.u(); lung = .15f + .7f * k.u(); dom = .1f + .4f * k.u(); tri = .2f * k.u(); }
  Segnali turno(int azione, float pert, bool pensiero) { Segnali s; triste = triste ? c->u() < .7f : c->u() < tri; bool prima = triste; float p = risp * (prima ? .35f : 1) * (.75f + .35f * pert); s.risposta = azione ? (c->u() < p ? 1 : -1) : 0; s.domanda = c->u() < (azione && s.risposta < 0 ? std::min(1.f, dom + .3f) : dom); s.triste = triste; s.lung = std::max(0.f, std::min(1.f, lung + .3f * (c->u() - .5f) + (s.risposta == 1 ? .1f : 0))); s.pertinenza = c->u() < .05f; s.novita = .3f + .7f * c->u(); s.pensiero = pensiero; return s; } };
}
