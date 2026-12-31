#!/bin/bash
# banco12.sh : dodici percorsi (GIRA = programma); stampa riusciti e quali cadono
R=$(mktemp -d /dev/shm/tmp/bXXXX); un() { timeout 60 ${GIRA:-/dev/shm/tmp/gira} $2 > $1/"${2// /_}"; }; export -f un
printf '%s\n' "c 22 .1 .2" "c 22 .1 -.2" "c 9 0 .15" "c 9 0 -.15" "c 18 .2 .15" "c 18 .2 -.15" "c 14 .25 .05" "1.5 0 .22 .2" "-1.5 .8 .22 .2" "0 1.5 .22 .2" "1 1 .22 .2" "-1.2 -1.5 .25 .2" | xargs -P 4 -I{} bash -c "un $R '{}'"
echo "$* : $(cat $R/* | grep -c 'esito 2')/12  cadono: $(grep -l 'esito 0' $R/* | xargs -n1 basename 2>/dev/null | tr '\n' ' ') contatti $(cat $R/* | grep -c '<')"; rm -r "$R"
