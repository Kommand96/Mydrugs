#!/bin/bash
cd /home/user/mydrugs/joi_matrix/joi65/prove
C=/home/user/joi65/dati/cv_it.txt; O=/home/user/joi65/conferma_vista
P65=/home/user/joi65/Joi_6_5_corpo_aspetto_movimento_gpl-3.0.html; P651=/home/user/joi65/Joi_6_5_1_brain512_corpo_gpl-3.0.html; P652=/home/user/joi65/Joi_6_5_2a_vista.html
for r in 3 4 5; do for u in reattivo casuale; do
  for v in v65 v651 k8 k1; do mkdir -p $O/$v/r$r
    case $v in v65) E=""; P=$P65;; v651) E=""; P=$P651;; k8) E="VISTA=8"; P=$P652;; k1) E="VISTA=1"; P=$P652;; esac
    echo "$E node prova_ciclo_previsione65.js $P $C $u 160 $O/$v/r$r/$u.json $r > $O/$v/r$r/$u.log 2>&1"
  done; done; done | xargs -P 2 -I{} bash -c "{}"
