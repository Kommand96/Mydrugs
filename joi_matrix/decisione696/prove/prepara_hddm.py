# Joi 6.9.6 — dati veri del compito di selezione probabilistica distribuiti con HDDM 1.0.1 (hddm/examples/rlddm_data.csv, BSD; 28 persone) → formato di gerarchico.cpp.  Uso: python3 -I prepara_hddm.py <rlddm_data.csv> <uscita.csv>   GPL-3.0.
import csv,sys
R=list(csv.DictReader(open(sys.argv[1]))); R.sort(key=lambda r:(int(r['subj_idx']),float(r['trial'])))      # dentro ogni coppia l'ordine delle prove è quello vero; fra coppie non conta, i valori sono separati
with open(sys.argv[2],'w') as f:
    for r in R: f.write(f"{r['subj_idx']},0,{r['split_by']},{1-int(float(r['response']))},{float(r['rt']):.5f},{int(float(r['feedback']))},2\n")      # scelta 0 = la figura premiata più spesso
print(len(R),'prove')
