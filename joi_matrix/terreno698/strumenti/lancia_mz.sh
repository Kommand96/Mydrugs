cd /home/user/v698; export SERVE=9 SIG=.5 MAN="A_TMZ_3:l:.3,A_TMF_3:l:.3,A_WF_3:l:.4,A_WFZ_3:l:.4,A_KD_3:l:.2,A_KZ_3:l:.3,A_WRA_3:l:.3,A_WCA_3:l:.3,A_WCZ_3:l:.3,A_WPOS_3:l:.3,A_WROT_3:l:.3,A_WSCH_3:l:.4,A_ERR_3:l:.2,A_ATTESA_3:l:.3,A_PPUNTA_3:l:.5,A_TRAC_3:l:.4" POSE=26
exec python3 taraD.py 8 10 .02 f0.json mz4.json 40 $(ls /home/user/v698/stati/dri?_*.bin) > mz4.log 2>&1
