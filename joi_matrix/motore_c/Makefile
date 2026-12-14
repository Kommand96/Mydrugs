# Joi MATRIX — motore in C nativo. MUJOCO = cartella del pacchetto Python mujoco (header + libmujoco.so)
MUJOCO ?= $(shell python -c "import mujoco,os;print(os.path.dirname(mujoco.__file__))")
CFLAGS ?= -O3 -march=native -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast -Wall -Wextra
prova_nativa: prova_nativa.c joi_motore.c joi_motore.h
	$(CC) $(CFLAGS) -I$(MUJOCO)/include -o $@ prova_nativa.c joi_motore.c -L$(MUJOCO) -l:libmujoco.so.3.17.0 -Wl,-rpath,$(MUJOCO) -lm
clean:
	rm -f prova_nativa
