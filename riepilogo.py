# da campioni.csv: mediana, 90 percentile, speedup ed efficienza per ogni configurazione
# due baseline:
#   speedup: rispetto al miglior sequenziale del grafo, fra i due kernel
#   speedup_relativo: rispetto allo stesso codice con 1 thread (stesso kernel e schedule)
# uso: python3 riepilogo.py cartella_risultati

import csv
import math
import statistics
import sys


# percentile con il metodo del rango piu' vicino
def percentile(valori, p):
    ordinati = sorted(valori)
    rango = math.ceil(p / 100 * len(ordinati))
    return ordinati[rango - 1]


def main():
    if len(sys.argv) < 2:
        print("uso: python3 riepilogo.py cartella_risultati")
        return
    cartella = sys.argv[1]

    # tempi raggruppati per configurazione
    tempi = {}
    with open(cartella + "/campioni.csv") as file:
        for riga in csv.DictReader(file):
            chiave = (riga["grafo"], riga["kernel"], riga["versione"], int(riga["thread"]), riga["schedule"])
            if chiave not in tempi:
                tempi[chiave] = []
            tempi[chiave].append(float(riga["tempo_s"]))

    # miglior sequenziale per ogni grafo
    migliore = {}
    for chiave in tempi:
        grafo, kernel, versione, thread, schedule = chiave
        if versione == "seq":
            mediana = statistics.median(tempi[chiave])
            if grafo not in migliore or mediana < migliore[grafo][0]:
                migliore[grafo] = (mediana, kernel)

    with open(cartella + "/riepilogo.csv", "w", newline="") as file:
        scrivi = csv.writer(file)
        scrivi.writerow(["grafo", "kernel", "versione", "thread", "schedule", "misure",
                         "mediana_s", "p90_s", "baseline", "speedup", "efficienza", "speedup_relativo"])
        for chiave in sorted(tempi):
            grafo, kernel, versione, thread, schedule = chiave
            valori = tempi[chiave]
            mediana = statistics.median(valori)
            base, kernelBase = migliore[grafo]
            speedup = base / mediana
            relativo = "-"
            if versione == "omp":
                unThread = statistics.median(tempi[(grafo, kernel, "omp", 1, schedule)])
                relativo = "%.3f" % (unThread / mediana)
            scrivi.writerow([grafo, kernel, versione, thread, schedule, len(valori),
                             "%.9f" % mediana, "%.9f" % percentile(valori, 90),
                             "seq " + kernelBase, "%.3f" % speedup, "%.3f" % (speedup / thread), relativo])


main()
