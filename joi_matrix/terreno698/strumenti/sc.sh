# sc.sh <json> "A=.. B=.." ... : scansione sugli stati kne, 4 in parallelo
J=$1; shift; printf '%s\n' "$@" | xargs -P 4 -d '\n' -I{} sh -c 'echo "{} => $(env {} bash /home/user/v698/v.sh '$J' ${FA:-6} ${AR:-8} ${DO:-.1} $(ls /home/user/v698/stati/${ST:-kne[1-8].bin}) | tail -1 | sed "s/ -0.30-0.18//g" | cut -c1-120)"' | sort -t'>' -k2 
