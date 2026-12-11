# tabelle del report (LaTeX) da grafi.csv e riepilogo.csv
# uso: python3 tabelle.py cartella_risultati
# scrive tabella_grafi.tex e tabella_chunk_kernel.tex nella stessa cartella

import csv
import sys

GRAFI = ["ca-GrQc", "ca-CondMat", "ca-AstroPh", "email-Enron", "facebook_combined"]
NOMI = {"ca-GrQc": "ca-GrQc", "ca-CondMat": "ca-CondMat", "ca-AstroPh": "ca-AstroPh",
        "email-Enron": "email-Enron", "facebook_combined": "ego-Facebook"}
CHUNK = ["static", "static,1", "static,16", "dynamic,1", "dynamic,16", "dynamic,64", "guided,16"]


def leggi(percorso):
    with open(percorso) as file:
        return list(csv.DictReader(file))


def migliaia(n):
    # 1351441 -> 1\,351\,441
    return "{:,}".format(int(n)).replace(",", "\\,")


def tabellaGrafi(cartella):
    righe = ["\\begin{tabular}{lrrrrrrrr}\n", "\\toprule\n",
             "Graph & $|V|$ & $|E|$ & avg.\\ degree & max degree & triangles & read (ms) & prep.\\ (ms) & $q$ \\\\\n",
             "\\midrule\n"]
    dati = {r["grafo"]: r for r in leggi(cartella + "/grafi.csv")}
    for grafo in GRAFI:
        r = dati[grafo]
        righe.append("%s & %s & %s & %s & %s & %s & %.1f & %.1f & %.3f \\\\\n" % (
            NOMI[grafo], migliaia(r["vertici"]), migliaia(r["archi"]), r["grado_medio"],
            r["grado_massimo"], migliaia(r["triangoli"]),
            float(r["tempo_lettura_s"]) * 1000, float(r["tempo_preparazione_s"]) * 1000,
            float(r["quota_tempo_max_fusione"])))
    righe += ["\\bottomrule\n", "\\end{tabular}\n"]
    with open(cartella + "/tabella_grafi.tex", "w") as file:
        file.writelines(righe)


def tabellaChunkKernel(cartella):
    riepilogo = leggi(cartella + "/riepilogo.csv")
    maxThread = max(int(r["thread"]) for r in riepilogo)
    speedup = {}
    mediana = {}
    for r in riepilogo:
        chiave = (r["grafo"], r["kernel"], r["versione"], int(r["thread"]), r["schedule"])
        speedup[chiave] = float(r["speedup"])
        mediana[chiave] = float(r["mediana_s"])

    intestazione = " & ".join("\\texttt{" + s + "}" for s in CHUNK)
    righe = ["\\begin{tabular}{l rr " + "r" * len(CHUNK) + " r}\n", "\\toprule\n",
             " & \\multicolumn{2}{c}{seq.\\ (ms)} & \\multicolumn{%d}{c}{merge, speedup at %d threads} & binary \\\\\n"
             % (len(CHUNK), maxThread),
             "Graph & merge & binary & " + intestazione + " & best \\\\\n",
             "\\midrule\n"]
    for grafo in GRAFI:
        fus = mediana[(grafo, "fusione", "seq", 1, "-")] * 1000
        bin_ = mediana[(grafo, "binaria", "seq", 1, "-")] * 1000
        valori = ["%.1f" % speedup[(grafo, "fusione", "omp", maxThread, s)] for s in CHUNK]
        miglioreBin = max(v for k, v in speedup.items()
                          if k[0] == grafo and k[1] == "binaria" and k[2] == "omp" and k[3] == maxThread)
        righe.append("%s & %.2f & %.2f & %s & %.1f \\\\\n" % (NOMI[grafo], fus, bin_, " & ".join(valori), miglioreBin))
    righe += ["\\bottomrule\n", "\\end{tabular}\n"]
    with open(cartella + "/tabella_chunk_kernel.tex", "w") as file:
        file.writelines(righe)


if len(sys.argv) < 2:
    print("uso: python3 tabelle.py cartella_risultati")
else:
    tabellaGrafi(sys.argv[1])
    tabellaChunkKernel(sys.argv[1])
