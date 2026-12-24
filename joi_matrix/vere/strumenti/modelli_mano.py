# Modi di chiedere un fatto scritti a mano nelle sette lingue, uno schema per ogni intenzione: completano i modelli tradotti dall'inglese. GPL-3.0.
# X = entità; ~ davanti a X = le forme dell'articolo; + = preposizione «di»; ^ = «in».
VAR = {'it': {'~': ['', 'il', 'la', 'lo', 'i', 'le'], '+': ['di', 'del', 'della', ''], '^': ['in', 'nel', 'nella', 'a', '']}, 'en': {'~': ['', 'the'], '+': ['of', 'of the'], '^': ['in', 'in the']},
 'es': {'~': ['', 'el', 'la', 'los'], '+': ['de', 'del', 'de la'], '^': ['en', 'en el', 'en la']}, 'fr': {'~': ['', 'le', 'la', 'les'], '+': ['de', 'du', 'de la', ''], '^': ['en', 'au', 'aux', 'dans la', 'à']},
 'de': {'~': ['', 'der', 'die', 'das'], '+': ['von', 'der', 'des', 'vom'], '^': ['in', 'in der', 'im']}, 'nl': {'~': ['', 'de', 'het'], '+': ['van', 'van de', 'van het'], '^': ['in', 'in de']}, 'pt': {'~': ['', 'o', 'a', 'os'], '+': ['de', 'do', 'da'], '^': ['em', 'no', 'na']}}
M = {
'it': '''capitale: qual è la capitale + X|capitale + X|che capitale ha ~ X|come si chiama la capitale + X
popolazione: quanti abitanti ha ~ X|quante persone vivono ^ X|popolazione + X|quanta gente vive ^ X|quanto è popolata ~ X
superficie: quanto è grande ~ X|quanto è estesa ~ X|superficie + X|che superficie ha ~ X
altezza: quanto è alto ~ X|quanto è alta ~ X|altezza + X|quanto misura ~ X
lunghezza: quanto è lungo ~ X|quanto è lunga ~ X|lunghezza + X|quanti chilometri è lungo ~ X
profondita: quanto è profondo ~ X|quanto è profonda ~ X|profondità + X
moneta: che moneta si usa ^ X|qual è la moneta + X|quale valuta si usa ^ X|con che moneta si paga ^ X
lingua: che lingua si parla ^ X|qual è la lingua ufficiale + X|che lingue si parlano ^ X|cosa parlano ^ X
autore: chi ha scritto ~ X|chi è l'autore + X|di chi è ~ X|da chi è stato scritto ~ X
pittore: chi ha dipinto ~ X|chi ha fatto ~ X|chi ha scolpito ~ X|di chi è il quadro X
scopritore: chi ha inventato ~ X|chi ha scoperto ~ X|chi è l'inventore + X|chi scoprì ~ X|chi inventò ~ X
scoperta: quando è stato inventato ~ X|quando è stata inventata ~ X|quando è stata scoperta ~ X|in che anno fu scoperto ~ X
velocita: quanto è veloce ~ X|a che velocità va ~ X|quanto corre ~ X|velocità massima + X|quanto va veloce ~ X
distanza: quanto dista ~ X dalla terra|quanto è lontano ~ X|distanza + X dalla terra|quanto è distante ~ X
atomico: qual è il numero atomico + X|numero atomico + X|che numero atomico ha ~ X
simbolo: qual è il simbolo chimico + X|simbolo chimico + X|che simbolo ha ~ X|simbolo + X
formula: qual è la formula + X|formula chimica + X|che formula ha ~ X
fusione: a che temperatura fonde ~ X|a quanti gradi si scioglie ~ X|punto di fusione + X
ebollizione: a che temperatura bolle ~ X|a quanti gradi bolle ~ X|punto di ebollizione + X
nato_quando: quando è nato X|quando è nata X|in che anno è nato X|data di nascita + X
nato_dove: dove è nato X|dove è nata X|dov'è nato X|in che città è nato X
morto_quando: quando è morto X|quando è morta X|in che anno è morto X|quando morì X
morto_dove: dove è morto X|dove è morta X|dov'è morto X
eta: quanti anni ha X|che età ha X|quanti anni aveva X quando è morto|età + X
fondatore: chi ha fondato ~ X|chi è il fondatore + X|chi ha creato ~ X
fondato: quando è stata fondata ~ X|quando è nata ~ X|in che anno è stata fondata ~ X
regista: chi ha diretto ~ X|chi è il regista + X|di chi è il film X
uscita: quando è uscito ~ X|in che anno è uscito ~ X|di che anno è ~ X
inizio: quando è cominciata ~ X|quando è iniziata ~ X|quando cominciò ~ X|in che anno è scoppiata ~ X
fine: quando è finita ~ X|quando è terminata ~ X|quando finì ~ X|in che anno è finita ~ X
gestazione: quanto dura la gravidanza + X|quanto dura la gestazione + X
vita: quanto vive ~ X|quanti anni vive ~ X|quanto vivono ~ X
temperatura: quanto è caldo ~ X|che temperatura ha ~ X|temperatura + X
peso: quanto pesa ~ X|peso + X|che massa ha ~ X
diametro: quanto è largo ~ X|diametro + X|che diametro ha ~ X
satelliti: quante lune ha ~ X|quali sono le lune + X|quali satelliti ha ~ X
confini: con quali paesi confina ~ X|con chi confina ~ X|quali stati confinano con ~ X
cima: qual è la montagna più alta + X|la cima più alta + X|il monte più alto ^ X
dove: dove si trova ~ X|dov'è ~ X|dove sta ~ X|in che città si trova ~ X
architetto: chi ha progettato ~ X|chi ha costruito ~ X|chi è l'architetto + X
costruito: quando è stato costruito ~ X|quando è stata costruita ~ X|in che anno fu costruito ~ X
compositore: chi ha composto ~ X|di chi è la musica + X|chi è il compositore + X
cantante: chi canta ~ X|di chi è la canzone X|chi cantava ~ X
coniuge: con chi è sposato X|chi è la moglie + X|chi è il marito + X
capo_stato: chi è il presidente + X|chi è il re + X|chi governa ~ X
foce: dove sfocia ~ X|in che mare sfocia ~ X
sorgente: dove nasce il fiume X|dove nasce ~ X
continente: in che continente è ~ X|in quale continente si trova ~ X
scientifico: qual è il nome scientifico + X|nome scientifico + X
materiale: di che cosa è fatto ~ X|di cosa è fatta ~ X|di che materiale è ~ X''',
'en': '''capitale: what is the capital + X|capital + X|what's X's capital
popolazione: how many people live ^ X|population + X|how many inhabitants does X have|what's the population + X
superficie: how big is ~ X|how large is ~ X|area + X|what is the area + X
altezza: how tall is ~ X|how high is ~ X|height + X|what is the height + X
lunghezza: how long is ~ X|length + X|how many kilometers long is ~ X|what is the length + X
profondita: how deep is ~ X|depth + X
moneta: what currency does X use|what currency is used ^ X|what money do they use ^ X|currency + X
lingua: what language do they speak ^ X|what languages are spoken ^ X|official language + X
autore: who wrote ~ X|who is the author + X|author + X|who was ~ X written by
pittore: who painted ~ X|who made ~ X|who sculpted ~ X|who is ~ X painted by
scopritore: who invented ~ X|who discovered ~ X|inventor + X|who came up with ~ X
scoperta: when was ~ X invented|when was ~ X discovered|what year was ~ X invented
velocita: how fast is ~ X|how fast can ~ X run|top speed + X|speed + X
distanza: how far is ~ X|how far away is ~ X|how far is ~ X from earth|distance to ~ X
atomico: what is the atomic number + X|atomic number + X|what atomic number does X have
simbolo: what is the chemical symbol for X|chemical symbol + X|what is the symbol for X
formula: what is the formula for X|chemical formula + X
fusione: at what temperature does X melt|melting point + X|when does X melt
ebollizione: at what temperature does X boil|boiling point + X
nato_quando: when was X born|what year was X born|birth date + X|when is X's birthday
nato_dove: where was X born|where is X from|birthplace + X
morto_quando: when did X die|what year did X die|date of death + X
morto_dove: where did X die
eta: how old is X|how old was X when he died|what age is X|age + X
fondatore: who founded ~ X|who is the founder + X|who started ~ X
fondato: when was ~ X founded|when was ~ X established|what year was ~ X founded
regista: who directed ~ X|who is the director + X
uscita: when did ~ X come out|when was ~ X released|what year is ~ X from
inizio: when did ~ X start|when did ~ X begin|what year did ~ X start
fine: when did ~ X end|when was ~ X over|what year did ~ X end
gestazione: how long are ~ X pregnant|how long is the pregnancy + X
vita: how long do ~ X live|how long does ~ X live|lifespan + X
temperatura: how hot is ~ X|temperature + X
peso: how much does ~ X weigh|how heavy is ~ X|weight + X|mass + X
diametro: how wide is ~ X|diameter + X
satelliti: how many moons does X have|what are the moons + X
confini: which countries border X|what borders X|who are X's neighbours
cima: what is the highest mountain ^ X|tallest mountain ^ X|highest point ^ X
dove: where is ~ X|where is ~ X located|what city is ~ X in
architetto: who designed ~ X|who built ~ X|architect + X
costruito: when was ~ X built|what year was ~ X built
compositore: who composed ~ X|who wrote the music for ~ X
cantante: who sings ~ X|who sang ~ X
coniuge: who is X married to|who is X's wife|who is X's husband
capo_stato: who is the president + X|who is the king + X
foce: where does ~ X flow into|what sea does ~ X flow into
sorgente: where does the river X start|source + X
continente: what continent is X in|which continent is X on
scientifico: what is the scientific name + X|scientific name + X
materiale: what is ~ X made of|what are ~ X made of''',
'es': '''capitale: cuál es la capital + X|capital + X|qué capital tiene X
popolazione: cuántos habitantes tiene X|cuánta gente vive ^ X|población + X|cuántas personas viven ^ X
superficie: qué tan grande es X|cómo de grande es ~ X|superficie + X|qué extensión tiene X
altezza: cuánto mide ~ X|qué altura tiene ~ X|altura + X|cómo de alto es ~ X
lunghezza: cuánto mide de largo ~ X|qué longitud tiene ~ X|longitud + X|cómo de largo es ~ X
profondita: qué profundidad tiene ~ X|profundidad + X|cómo de profundo es ~ X
moneta: qué moneda se usa ^ X|cuál es la moneda + X|qué moneda tiene X
lingua: qué idioma se habla ^ X|qué lengua hablan ^ X|cuál es el idioma oficial + X
autore: quién escribió ~ X|quién es el autor + X|de quién es ~ X|autor + X
pittore: quién pintó ~ X|quién hizo ~ X|quién esculpió ~ X|de quién es el cuadro X
scopritore: quién inventó ~ X|quién descubrió ~ X|quién es el inventor + X
scoperta: cuándo se inventó ~ X|cuándo se descubrió ~ X|en qué año se inventó ~ X
velocita: qué velocidad tiene ~ X|a qué velocidad va ~ X|cuánto corre ~ X|qué tan rápido es ~ X
distanza: a qué distancia está ~ X|qué tan lejos está ~ X|a qué distancia está ~ X de la tierra
atomico: cuál es el número atómico + X|número atómico + X
simbolo: cuál es el símbolo químico + X|símbolo químico + X|cuál es el símbolo + X
formula: cuál es la fórmula + X|fórmula química + X
fusione: a qué temperatura se funde ~ X|a cuántos grados se derrite ~ X|punto de fusión + X
ebollizione: a qué temperatura hierve ~ X|a cuántos grados hierve ~ X|punto de ebullición + X
nato_quando: cuándo nació X|en qué año nació X|fecha de nacimiento + X
nato_dove: dónde nació X|de dónde es X|en qué ciudad nació X
morto_quando: cuándo murió X|en qué año murió X|cuándo falleció X
morto_dove: dónde murió X
eta: cuántos años tiene X|qué edad tiene X|cuántos años tenía X cuando murió
fondatore: quién fundó ~ X|quién es el fundador + X
fondato: cuándo se fundó ~ X|en qué año se fundó ~ X
regista: quién dirigió ~ X|quién es el director + X
uscita: cuándo salió ~ X|cuándo se estrenó ~ X|de qué año es ~ X
inizio: cuándo empezó ~ X|cuándo comenzó ~ X|en qué año empezó ~ X
fine: cuándo terminó ~ X|cuándo acabó ~ X|en qué año terminó ~ X
gestazione: cuánto dura el embarazo + X|cuánto dura la gestación + X
vita: cuánto vive ~ X|cuántos años vive ~ X|cuánto viven ~ X
temperatura: qué temperatura tiene ~ X|cómo de caliente está ~ X
peso: cuánto pesa ~ X|peso + X|qué masa tiene ~ X
diametro: qué diámetro tiene ~ X|diámetro + X
satelliti: cuántas lunas tiene X|cuáles son las lunas + X
confini: con qué países limita X|con quién hace frontera X|qué países rodean X
cima: cuál es la montaña más alta + X|el pico más alto + X
dove: dónde está ~ X|dónde se encuentra ~ X|en qué ciudad está ~ X
architetto: quién diseñó ~ X|quién construyó ~ X|arquitecto + X
costruito: cuándo se construyó ~ X|en qué año se construyó ~ X
compositore: quién compuso ~ X|de quién es la música + X
cantante: quién canta ~ X|de quién es la canción X
coniuge: con quién está casado X|quién es la mujer + X|quién es el marido + X
capo_stato: quién es el presidente + X|quién es el rey + X|quién gobierna X
foce: dónde desemboca ~ X|en qué mar desemboca ~ X
sorgente: dónde nace el río X
continente: en qué continente está X|a qué continente pertenece X
scientifico: cuál es el nombre científico + X|nombre científico + X
materiale: de qué está hecho ~ X|de qué material es ~ X''',
'fr': '''capitale: quelle est la capitale + X|capitale + X|c'est quoi la capitale + X
popolazione: combien d'habitants a ~ X|combien d'habitants compte ~ X|population + X|combien de personnes vivent ^ X
superficie: quelle est la superficie + X|superficie + X|quelle est la taille + X
altezza: quelle est la hauteur + X|combien mesure ~ X|hauteur + X|quelle hauteur fait ~ X
lunghezza: quelle est la longueur + X|combien de kilomètres fait ~ X|longueur + X|quelle longueur fait ~ X
profondita: quelle est la profondeur + X|profondeur + X|quelle profondeur fait ~ X
moneta: quelle monnaie utilise-t-on ^ X|quelle est la monnaie + X|quelle devise ^ X
lingua: quelle langue parle-t-on ^ X|quelle est la langue officielle + X|on parle quelle langue ^ X
autore: qui a écrit ~ X|qui est l'auteur + X|de qui est ~ X
pittore: qui a peint ~ X|qui a fait ~ X|qui a sculpté ~ X|de qui est le tableau X
scopritore: qui a inventé ~ X|qui a découvert ~ X|qui est l'inventeur + X
scoperta: quand a été inventé ~ X|quand a-t-on découvert ~ X|quand a-t-on inventé ~ X
velocita: à quelle vitesse va ~ X|à quelle vitesse court ~ X|vitesse + X|quelle est la vitesse + X
distanza: à quelle distance est ~ X|à quelle distance se trouve ~ X de la terre|distance + X
atomico: quel est le numéro atomique + X|numéro atomique + X
simbolo: quel est le symbole chimique + X|symbole chimique + X|quel est le symbole + X
formula: quelle est la formule + X|formule chimique + X
fusione: à quelle température fond ~ X|point de fusion + X
ebollizione: à quelle température bout ~ X|point d'ébullition + X
nato_quando: quand est né X|quand est née X|en quelle année est né X|date de naissance + X
nato_dove: où est né X|où est née X|d'où vient X
morto_quando: quand est mort X|quand est morte X|en quelle année est mort X
morto_dove: où est mort X|où est morte X
eta: quel âge a X|quel âge avait X à sa mort|âge + X
fondatore: qui a fondé ~ X|qui est le fondateur + X|qui a créé ~ X
fondato: quand a été fondé ~ X|en quelle année a été fondée ~ X
regista: qui a réalisé ~ X|qui est le réalisateur + X
uscita: quand est sorti ~ X|en quelle année est sorti ~ X|de quelle année date ~ X
inizio: quand a commencé ~ X|en quelle année a commencé ~ X
fine: quand s'est terminée ~ X|quand a fini ~ X|en quelle année s'est terminée ~ X
gestazione: combien de temps dure la grossesse + X|durée de gestation + X
vita: combien de temps vit ~ X|combien d'années vit ~ X
temperatura: quelle est la température + X|température + X
peso: combien pèse ~ X|poids + X|quelle est la masse + X
diametro: quel est le diamètre + X|diamètre + X
satelliti: combien de lunes a ~ X|quelles sont les lunes + X
confini: quels pays bordent ~ X|avec quels pays ~ X a une frontière|quels sont les pays voisins + X
cima: quelle est la plus haute montagne + X|le point culminant + X
dove: où se trouve ~ X|où est ~ X|dans quelle ville se trouve ~ X
architetto: qui a construit ~ X|qui a conçu ~ X|architecte + X
costruito: quand a été construit ~ X|en quelle année a été construite ~ X
compositore: qui a composé ~ X|de qui est la musique + X
cantante: qui chante ~ X|de qui est la chanson X
coniuge: avec qui est marié X|qui est la femme + X|qui est le mari + X
capo_stato: qui est le président + X|qui est le roi + X
foce: où se jette ~ X|dans quelle mer se jette ~ X
sorgente: où prend sa source ~ X
continente: sur quel continent se trouve ~ X|dans quel continent est ~ X
scientifico: quel est le nom scientifique + X|nom scientifique + X
materiale: en quoi est fait ~ X|de quoi est fait ~ X|en quelle matière est ~ X''',
'de': '''capitale: was ist die Hauptstadt + X|wie heißt die Hauptstadt + X|Hauptstadt + X
popolazione: wie viele Einwohner hat ~ X|wie viele Menschen leben ^ X|Bevölkerung + X
superficie: wie groß ist ~ X|Fläche + X|wie groß ist die Fläche + X
altezza: wie hoch ist ~ X|Höhe + X|wie groß ist ~ X hoch
lunghezza: wie lang ist ~ X|Länge + X|wie viele Kilometer lang ist ~ X
profondita: wie tief ist ~ X|Tiefe + X
moneta: welche Währung hat X|womit bezahlt man ^ X|welches Geld benutzt man ^ X|Währung + X
lingua: welche Sprache spricht man ^ X|was spricht man ^ X|Amtssprache + X
autore: wer schrieb ~ X|wer hat ~ X geschrieben|von wem ist ~ X|Autor + X
pittore: wer malte ~ X|wer hat ~ X gemalt|wer schuf ~ X|von wem ist das Bild X
scopritore: wer hat ~ X erfunden|wer erfand ~ X|wer entdeckte ~ X|wer hat ~ X entdeckt
scoperta: wann wurde ~ X erfunden|wann wurde ~ X entdeckt|in welchem Jahr wurde ~ X entdeckt
velocita: wie schnell ist ~ X|wie schnell läuft ~ X|Geschwindigkeit + X
distanza: wie weit ist ~ X entfernt|wie weit ist ~ X von der Erde entfernt|Entfernung zum X
atomico: welche Ordnungszahl hat X|Ordnungszahl + X
simbolo: was ist das chemische Symbol für X|chemisches Zeichen + X|Symbol für X
formula: was ist die Formel + X|chemische Formel + X
fusione: bei welcher Temperatur schmilzt X|wann schmilzt X|Schmelzpunkt + X
ebollizione: bei welcher Temperatur kocht X|bei wie viel Grad siedet X|Siedepunkt + X
nato_quando: wann wurde X geboren|in welchem Jahr wurde X geboren|wann ist X geboren
nato_dove: wo wurde X geboren|woher kommt X|wo ist X geboren
morto_quando: wann starb X|wann ist X gestorben|in welchem Jahr starb X
morto_dove: wo starb X|wo ist X gestorben
eta: wie alt ist X|wie alt wurde X|Alter + X
fondatore: wer hat ~ X gegründet|wer gründete ~ X|Gründer + X
fondato: wann wurde ~ X gegründet|in welchem Jahr wurde ~ X gegründet
regista: wer hat bei X Regie geführt|wer ist der Regisseur + X
uscita: wann kam ~ X heraus|wann ist ~ X erschienen|aus welchem Jahr ist ~ X
inizio: wann begann ~ X|wann fing ~ X an|wann hat ~ X begonnen
fine: wann endete ~ X|wann war ~ X zu Ende|in welchem Jahr endete ~ X
gestazione: wie lange ist ~ X schwanger|wie lange dauert die Schwangerschaft + X
vita: wie alt wird ~ X|wie lange lebt ~ X|wie lange leben X
temperatura: wie heiß ist ~ X|Temperatur + X
peso: wie schwer ist ~ X|wie viel wiegt ~ X|Gewicht + X
diametro: welchen Durchmesser hat ~ X|Durchmesser + X
satelliti: wie viele Monde hat ~ X|welche Monde hat ~ X
confini: an welche Länder grenzt ~ X|welche Länder grenzen an ~ X|Nachbarländer + X
cima: was ist der höchste Berg ^ X|höchster Berg + X
dove: wo liegt ~ X|wo ist ~ X|wo steht ~ X|in welcher Stadt ist ~ X
architetto: wer hat ~ X gebaut|wer baute ~ X|Architekt + X
costruito: wann wurde ~ X gebaut|in welchem Jahr wurde ~ X erbaut
compositore: wer komponierte ~ X|wer hat ~ X komponiert
cantante: wer singt ~ X|von wem ist das Lied X
coniuge: mit wem ist X verheiratet|wer ist die Frau von X|wer ist der Mann von X
capo_stato: wer ist der Präsident + X|wer ist der König + X
foce: wohin fließt ~ X|wo mündet ~ X|in welches Meer mündet ~ X
sorgente: wo entspringt ~ X
continente: auf welchem Kontinent liegt ~ X
scientifico: wie lautet der wissenschaftliche Name + X|wissenschaftlicher Name + X
materiale: woraus besteht ~ X|woraus ist ~ X gemacht|aus welchem Material ist ~ X''',
'nl': '''capitale: wat is de hoofdstad + X|hoofdstad + X|hoe heet de hoofdstad + X
popolazione: hoeveel inwoners heeft ~ X|hoeveel mensen wonen er ^ X|bevolking + X
superficie: hoe groot is ~ X|oppervlakte + X
altezza: hoe hoog is ~ X|hoogte + X|hoe lang is ~ X hoog
lunghezza: hoe lang is ~ X|lengte + X|hoeveel kilometer lang is ~ X
profondita: hoe diep is ~ X|diepte + X
moneta: welke munt gebruikt men ^ X|welke valuta heeft X|waarmee betaal je ^ X
lingua: welke taal spreken ze ^ X|welke taal spreekt men ^ X|officiële taal + X
autore: wie schreef ~ X|wie heeft ~ X geschreven|wie is de schrijver + X|van wie is ~ X
pittore: wie schilderde ~ X|wie heeft ~ X geschilderd|wie maakte ~ X
scopritore: wie heeft ~ X uitgevonden|wie vond ~ X uit|wie ontdekte ~ X|wie heeft ~ X ontdekt
scoperta: wanneer werd ~ X uitgevonden|wanneer is ~ X uitgevonden|wanneer is ~ X ontdekt
velocita: hoe snel is ~ X|hoe snel gaat ~ X|hoe hard rent ~ X|snelheid + X
distanza: hoe ver is ~ X|hoe ver staat ~ X van de aarde|afstand tot ~ X
atomico: wat is het atoomnummer + X|atoomnummer + X|welk atoomnummer heeft X
simbolo: wat is het chemische symbool + X|chemisch symbool + X|symbool voor X
formula: wat is de formule + X|chemische formule + X
fusione: bij welke temperatuur smelt X|smeltpunt + X
ebollizione: bij welke temperatuur kookt X|kookpunt + X
nato_quando: wanneer is X geboren|wanneer werd X geboren|in welk jaar is X geboren
nato_dove: waar is X geboren|waar komt X vandaan|waar werd X geboren
morto_quando: wanneer is X overleden|wanneer stierf X|in welk jaar stierf X
morto_dove: waar is X overleden|waar stierf X
eta: hoe oud is X|hoe oud werd X|leeftijd + X
fondatore: wie heeft ~ X opgericht|wie richtte ~ X op|oprichter + X
fondato: wanneer is ~ X opgericht|in welk jaar werd ~ X opgericht|wanneer werd ~ X gesticht
regista: wie regisseerde ~ X|wie is de regisseur + X
uscita: wanneer kwam ~ X uit|uit welk jaar komt ~ X
inizio: wanneer begon ~ X|wanneer is ~ X begonnen
fine: wanneer eindigde ~ X|wanneer was ~ X afgelopen|wanneer is ~ X geëindigd
gestazione: hoe lang is ~ X zwanger|hoe lang duurt de dracht + X
vita: hoe oud wordt ~ X|hoe lang leeft ~ X|hoe oud worden X
temperatura: hoe heet is ~ X|temperatuur + X
peso: hoe zwaar is ~ X|hoeveel weegt ~ X|gewicht + X
diametro: wat is de diameter + X|doorsnee + X
satelliti: hoeveel manen heeft ~ X|welke manen heeft ~ X
confini: aan welke landen grenst ~ X|welke landen grenzen aan ~ X|buurlanden + X
cima: wat is de hoogste berg + X|hoogste berg ^ X
dove: waar ligt ~ X|waar is ~ X|waar staat ~ X|in welke stad staat ~ X
architetto: wie heeft ~ X gebouwd|wie ontwierp ~ X|architect + X
costruito: wanneer is ~ X gebouwd|in welk jaar werd ~ X gebouwd
compositore: wie componeerde ~ X|wie heeft ~ X gecomponeerd
cantante: wie zingt ~ X|van wie is het liedje X
coniuge: met wie is X getrouwd|wie is de vrouw van X|wie is de man van X
capo_stato: wie is de president + X|wie is de koning + X
foce: waar mondt ~ X uit|in welke zee mondt ~ X uit
sorgente: waar ontspringt ~ X
continente: in welk werelddeel ligt ~ X|op welk continent ligt ~ X
scientifico: wat is de wetenschappelijke naam + X|wetenschappelijke naam + X
materiale: waar is ~ X van gemaakt|waarvan is ~ X gemaakt''',
'pt': '''capitale: qual é a capital + X|capital + X|que capital tem X
popolazione: quantos habitantes tem ~ X|quantas pessoas vivem ^ X|população + X|quantas pessoas moram ^ X
superficie: qual é a área + X|qual é o tamanho + X|superfície + X|quão grande é ~ X
altezza: qual é a altura + X|que altura tem ~ X|altura + X|quanto mede ~ X
lunghezza: qual é o comprimento + X|quantos quilómetros tem ~ X|comprimento + X|que comprimento tem ~ X|qual é a extensão + X
profondita: qual é a profundidade + X|profundidade + X
moneta: que moeda se usa ^ X|qual é a moeda + X|qual a moeda usada ^ X
lingua: que língua se fala ^ X|qual é a língua oficial + X|qual idioma se fala ^ X
autore: quem escreveu ~ X|quem é o autor + X|de quem é ~ X
pittore: quem pintou ~ X|quem fez ~ X|quem esculpiu ~ X|de quem é o quadro X
scopritore: quem inventou ~ X|quem descobriu ~ X|quem é o inventor + X
scoperta: quando foi inventado ~ X|quando foi inventada ~ X|quando foi descoberta ~ X|em que ano foi descoberto ~ X
velocita: qual é a velocidade + X|a que velocidade vai ~ X|quão rápido é ~ X|velocidade + X
distanza: a que distância está ~ X|qual a distância + X|a que distância está ~ X da terra
atomico: qual é o número atómico + X|número atômico + X
simbolo: qual é o símbolo químico + X|símbolo químico + X|qual é o símbolo + X
formula: qual é a fórmula + X|fórmula química + X
fusione: a que temperatura derrete ~ X|a que temperatura funde ~ X|ponto de fusão + X
ebollizione: a que temperatura ferve ~ X|ponto de ebulição + X
nato_quando: quando nasceu X|em que ano nasceu X|data de nascimento + X
nato_dove: onde nasceu X|de onde é X|em que cidade nasceu X
morto_quando: quando morreu X|em que ano morreu X|quando faleceu X
morto_dove: onde morreu X
eta: quantos anos tem X|que idade tem X|qual a idade + X|quantos anos tinha X quando morreu
fondatore: quem fundou ~ X|quem é o fundador + X|quem criou ~ X
fondato: quando foi fundada ~ X|em que ano foi fundado ~ X
regista: quem dirigiu ~ X|quem realizou ~ X|quem é o realizador + X|quem é o diretor + X
uscita: quando saiu ~ X|quando foi lançado ~ X|de que ano é ~ X
inizio: quando começou ~ X|em que ano começou ~ X
fine: quando acabou ~ X|quando terminou ~ X|em que ano terminou ~ X
gestazione: quanto dura a gravidez + X|quanto dura a gestação + X
vita: quanto tempo vive ~ X|quantos anos vive ~ X
temperatura: qual é a temperatura + X|temperatura + X
peso: quanto pesa ~ X|peso + X|qual é a massa + X
diametro: qual é o diâmetro + X|diâmetro + X
satelliti: quantas luas tem ~ X|quais são as luas + X
confini: com que países faz fronteira ~ X|quais países fazem fronteira com ~ X
cima: qual é a montanha mais alta + X|ponto mais alto + X
dove: onde fica ~ X|onde está ~ X|em que cidade fica ~ X
architetto: quem projetou ~ X|quem construiu ~ X|arquiteto + X
costruito: quando foi construído ~ X|em que ano foi construída ~ X
compositore: quem compôs ~ X|de quem é a música + X
cantante: quem canta ~ X|de quem é a canção X
coniuge: com quem é casado X|quem é a mulher + X|quem é o marido + X
capo_stato: quem é o presidente + X|quem é o rei + X
foce: onde desagua ~ X|em que mar desagua ~ X
sorgente: onde nasce o rio X
continente: em que continente fica ~ X
scientifico: qual é o nome científico + X|nome científico + X
materiale: de que é feito ~ X|de que material é ~ X'''}
def modelli(L):
    """[(domanda con X, intenzione)] con tutte le forme degli articoli"""
    o = []
    for r in M[L].split('\n'):
        i, mm = r.split(': ', 1)
        for m in mm.split('|'):
            t = [m]
            for s, vv in VAR[L].items():
                if s in m: t = [x.replace(s, v) for x in t for v in vv]
            o += [(' '.join(x.split()), i.strip()) for x in t]
    return o
if __name__ == '__main__':
    import intenti as N
    for L in M: m = modelli(L); print(L, len(m), {i for _, i in m} - set(N.INT))
