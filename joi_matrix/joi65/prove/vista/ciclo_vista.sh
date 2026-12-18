#!/bin/bash
cd /home/user/mydrugs/joi_matrix/joi65/prove
P=/home/user/joi65/Joi_6_5_2a_vista.html; C=/home/user/joi65/dati/cv_it.txt; O=/home/user/joi65/ciclo_vista
for r in 0 1 2; do for k in 16 32 64; do mkdir -p $O/k$k/r$r
  echo "VISTA=$k node prova_ciclo_previsione65.js $P $C reattivo 160 $O/k$k/r$r/reattivo.json $r > $O/k$k/r$r/reattivo.log 2>&1"; done; done | xargs -P 3 -I{} bash -c "{}"
