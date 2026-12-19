#!/usr/bin/env python3
"""Genera JoiSetup.mo a partire da Physiomodel.Setup.ConstantSetup.

ConstantSetup legge i suoi 65 segnali da io/input.txt con readReal: nella FMU
diventano `calculatedParameter` e quindi NON sono scrivibili con fmi2SetReal.
JoiSetup e' la stessa identica cosa, ma ogni segnale e' pilotato da un
parametro di primo livello con valore letterale (`az_<Nome>`), che la FMU
esporta come `causality="parameter" variability="tunable"`: scrivibile fra un
passo e l'altro. I valori predefiniti sono quelli che ConstantSetup ottiene da
io/input.txt, letti dalla FMU gia' costruita (setup_k_valori.json), quindi a
parita' di comandi JoiSetup e ConstantSetup danno lo stesso corpo.

Uso: genera_setup.py <package.mo di Physiomodel> <setup_k_valori.json> <uscita.mo>
"""
import json
import re
import sys

PRIMA, DOPO = "    model ConstantSetup", "    end ConstantSetup;"


def estrai_blocco(sorgente: str) -> str:
    i = sorgente.index(PRIMA)
    j = sorgente.index(DOPO, i)
    return sorgente[i:j]


def dichiarazioni(blocco: str):
    """[(tipo, nome)] nell'ordine in cui compaiono."""
    protetta = blocco.split("protected", 1)[1].split("\n    equation", 1)[0]
    fuori = []
    for pezzo in protetta.split(";"):
        testo = pezzo.split("annotation")[0].replace("\n", " ").strip()
        m = re.match(r"^T\.(\w+)\s+(\w+)\s*\(", testo)
        if m:
            fuori.append((m.group(1), m.group(2)))
    return fuori


def collegamenti(blocco: str):
    """{nome del componente: nome del segnale sul bus}."""
    equazioni = blocco[blocco.index("\n    equation"):]
    coppie = {}
    for m in re.finditer(r"\bconnect\s*\(\s*([\w.]+)\s*\.\s*y\s*,\s*busConnector\s*\.\s*(\w+)\s*\)",
                         equazioni, re.S):
        coppie[m.group(1).strip()] = m.group(2)
    return coppie


def principale(percorso_mo: str, percorso_valori: str, uscita: str) -> None:
    sorgente = open(percorso_mo, encoding="utf-8", errors="replace").read()
    blocco = estrai_blocco(sorgente)
    decl = dichiarazioni(blocco)
    conn = collegamenti(blocco)
    valori = json.load(open(percorso_valori))

    mancanti = [n for _, n in decl if n not in conn]
    if mancanti:
        raise SystemExit("segnali senza connect: " + ", ".join(mancanti))
    senza_valore = [n for _, n in decl if n not in valori]
    if senza_valore:
        raise SystemExit("segnali senza valore predefinito: " + ", ".join(senza_valore))

    r = []
    r.append('model JoiSetup')
    r.append('  "Ambiente e ingressi del corpo di Joi: come Physiomodel.Setup.ConstantSetup,')
    r.append('   ma ogni segnale e\' comandabile dall\'esterno (parametri tunable della FMU)"')
    r.append("  extends Physiolibrary.Icons.Setup;")
    r.append("")
    r.append("  // Valori di partenza identici a quelli che ConstantSetup legge da io/input.txt.")
    for tipo, nome in decl:
        v = repr(float(valori[nome]["v"]))
        m = re.search(r'(?<![a-zA-Z])unit="(.*?)"', valori[nome].get("attr", ""))
        unita = m.group(1) if m else ""
        # Evaluate=false: senza, OpenModelica sostituisce il valore nelle equazioni e il
        # parametro sparisce dall'FMU (o ci resta come "fixed", non scrivibile).
        r.append(f"  parameter Physiolibrary.Types.{tipo} az_{nome} = {v}")
        r.append(f'    "{conn[nome]} [{unita}]" annotation (Evaluate=false);')
    r.append("")
    r.append("  Physiolibrary.Types.BusConnector busConnector")
    r.append("    annotation (Placement(transformation(extent={{-20,-20},{20,20}}),")
    r.append("      iconTransformation(extent={{60,40},{100,80}})));")
    r.append("protected")
    for tipo, nome in decl:
        r.append(f"  Physiolibrary.Types.Constants.{tipo}Const {nome}(k=az_{nome});")
    r.append("equation")
    for _, nome in decl:
        r.append(f"  connect({nome}.y, busConnector.{conn[nome]});")
    r.append("  annotation (Icon(coordinateSystem(preserveAspectRatio=true,")
    r.append("    extent={{-100,-100},{100,100}}), graphics={Text(extent={{-120,-42},{122,-76}},")
    r.append('    lineColor={0,0,255}, textString="%name")}));')
    r.append("end JoiSetup;")
    open(uscita, "w").write("\n".join(r) + "\n")
    print(f"{uscita}: {len(decl)} segnali comandabili")


if __name__ == "__main__":
    principale(*sys.argv[1:4])
