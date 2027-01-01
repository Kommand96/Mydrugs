# pz.sh : pensa da tutti gli stati $ST (default alte1..8), fase $FA, in parallelo
cd /dev/shm/tmp; for i in ${SEMI:-1 2 3 4 5 6 7 8}; do echo $i; done | xargs -P 4 -I{} sh -c 'bash /home/user/v698/con.sh ${J:-/home/user/v698/mz2.json} ${PR:-./pensa} ${CA:-0 0 0} f /home/user/v698/stati/${ST:-alte}{}.bin ${FA:-6} | sed "s/^/{}: /"'
