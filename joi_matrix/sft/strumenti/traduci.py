# Traduzione locale en -> {it,es,fr,de,nl,pt} con modelli OPUS-MT (CC BY 4.0) in CTranslate2.
# Uso come modulo: Traduttore(lingua).traduci(lista_frasi)
import os, sys, time
import ctranslate2, sentencepiece as spm

BASE = os.environ.get('JOI_MT', '/home/user/hannah/mt')
PREFISSO = {'pt': '>>por<<'}   # modello tc-big multi-variante: portoghese europeo

class Traduttore:
    def __init__(self, lingua, threads=4, verso=None):
        # 4 traduzioni in parallelo da 1 thread: tre volte più veloce di una da 4 (misurato, stesso fascio 2)
        d = os.path.join(BASE, verso or ('en-' + lingua))   # verso='it-en' ecc. per la ritraduzione
        self.lingua = lingua
        self.tr = ctranslate2.Translator(d, device='cpu', compute_type='int8',
                                         inter_threads=threads, intra_threads=1)
        self.src = spm.SentencePieceProcessor(model_file=os.path.join(d, 'source.spm'))
        self.tgt = spm.SentencePieceProcessor(model_file=os.path.join(d, 'target.spm'))
        self.pre = None if verso else PREFISSO.get(lingua)

    def traduci(self, frasi, beam=2, batch=32, no_rip=4):
        toks = []
        for f in frasi:
            t = self.src.encode(f, out_type=str)[:200]
            if self.pre: t = [self.pre] + t
            toks.append(t + ['</s>'])
        out = self.tr.translate_batch(toks, beam_size=beam, max_batch_size=batch,
                                      batch_type='examples', max_decoding_length=256,
                                      no_repeat_ngram_size=no_rip)   # niente cicli «Hey, hey, hey, …» (visti in de)
        return [self.tgt.decode(r.hypotheses[0]) for r in out]

if __name__ == '__main__':
    prove = ["Hey, how was your day?", "I missed you so much today.",
             "That's so sweet of you! What are you up to tonight?",
             "I'm sorry you're feeling down. Do you want to talk about it?",
             "Haha, you're such a tease!", "My boss yelled at me again.",
             "Good morning! Did you sleep well?", "I love you too."]
    for l in sys.argv[1:] or ['it', 'es', 'fr', 'de', 'nl', 'pt']:
        T = Traduttore(l)
        T.traduci(prove[:2])
        t0 = time.time(); r = T.traduci(prove * 32); dt = time.time() - t0
        print(f'== {l}: {len(prove)*32/dt:.1f} frasi/s')
        for a in r[:8]: print('   ', a)
