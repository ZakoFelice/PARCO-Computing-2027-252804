# lancia ./triangoli su grafi, kernel, thread e schedule e salva i dati grezzi
# uso: python3 misura.py cartella_risultati [thread]   (es. risultati/mac oppure risultati/cluster 1,2,4,8,16,32)

import csv
import os
import subprocess
import sys

GRAFI = ["ca-GrQc", "ca-CondMat", "ca-AstroPh", "email-Enron", "facebook_combined"]
KERNEL = ["fusione", "binaria"]
THREAD = [1, 2, 4, 8, 16]
SCHEDULE = ["static", "static,1", "static,16", "dynamic,1", "dynamic,16", "dynamic,64", "guided,16"]
RIPETIZIONI = 10

# affinita': un thread per core, thread vicini al thread principale
PLACES = "cores"
PROC_BIND = "close"
# attesa attiva: alle barriere i thread girano invece di addormentarsi,
# cosi' il tempo misurato non comprende il loro risveglio
WAIT_POLICY = "active"


# esegue il programma e legge le righe "chiave: valore"
def lancia(grafo, kernel, versione, thread, schedule):
    os.environ["OMP_NUM_THREADS"] = str(thread)
    os.environ["OMP_SCHEDULE"] = schedule
    os.environ["OMP_DYNAMIC"] = "false"
    os.environ["OMP_PLACES"] = PLACES
    os.environ["OMP_PROC_BIND"] = PROC_BIND
    os.environ["OMP_WAIT_POLICY"] = WAIT_POLICY
    comando = ["./triangoli", "grafi/" + grafo + ".txt", kernel, versione, str(RIPETIZIONI)]
    uscita = subprocess.run(comando, capture_output=True, text=True, check=True)

    valori = {}
    tempi = []
    for riga in uscita.stdout.splitlines():
        chiave, valore = riga.split(": ", 1)
        if chiave.startswith("tempo conteggio"):
            tempi.append(valore.split()[0])
        else:
            valori[chiave] = valore
    return valori, tempi


# hardware, software e versione del codice
def salvaSetup(cartella):
    comandi = [
        "hostname", "date", "uname -a",
        "lscpu || sysctl -n machdep.cpu.brand_string hw.ncpu hw.perflevel0.physicalcpu hw.perflevel1.physicalcpu",
        "sysctl hw.memsize hw.cachelinesize hw.l1dcachesize hw.l2cachesize || free -h",
        "g++ --version || clang++ --version",
        "brew list --versions libomp || ldd ./triangoli | grep -i omp",
        "git rev-parse HEAD",
        # modifiche al codice non committate (i risultati si stanno scrivendo, quindi esclusi)
        "git status --short -- . ':(exclude)risultati'",
        "echo OMP_PLACES=cores OMP_PROC_BIND=close OMP_DYNAMIC=false OMP_WAIT_POLICY=active",
        # affinita' applicata davvero
        "OMP_NUM_THREADS=4 OMP_PLACES=cores OMP_PROC_BIND=close OMP_WAIT_POLICY=active OMP_DISPLAY_ENV=VERBOSE OMP_DISPLAY_AFFINITY=TRUE ./triangoli test/k4.txt fusione omp 1 2>&1",
    ]
    with open(cartella + "/setup.txt", "w") as file:
        for comando in comandi:
            risultato = subprocess.run(comando, shell=True, capture_output=True, text=True)
            file.write("$ " + comando + "\n" + risultato.stdout + "\n")


def main():
    if len(sys.argv) < 2:
        print("uso: python3 misura.py cartella_risultati [thread]")
        return
    cartella = sys.argv[1]
    # elenco dei thread facoltativo, separato da virgole (deve contenere 1)
    listaThread = THREAD
    if len(sys.argv) >= 3:
        listaThread = [int(t) for t in sys.argv[2].split(",")]
    os.makedirs(cartella, exist_ok=True)
    salvaSetup(cartella)

    campioni = open(cartella + "/campioni.csv", "w", newline="")
    scriviCampioni = csv.writer(campioni)
    scriviCampioni.writerow(["grafo", "kernel", "versione", "thread", "schedule", "ripetizione", "tempo_s"])

    lavoro = open(cartella + "/lavoro.csv", "w", newline="")
    scriviLavoro = csv.writer(lavoro)
    scriviLavoro.writerow(["grafo", "kernel", "thread", "schedule", "passi_max_media", "passi_max_min", "tempo_max_min"])

    grafi = open(cartella + "/grafi.csv", "w", newline="")
    scriviGrafi = csv.writer(grafi)
    scriviGrafi.writerow(["grafo", "vertici", "archi", "grado_medio", "grado_massimo",
                          "avanti_massimo", "triangoli", "tempo_lettura_s", "tempo_preparazione_s",
                          "quota_vertice_max_fusione", "quota_vertice_max_binaria",
                          "quota_tempo_max_fusione", "quota_tempo_max_binaria"])

    for grafo in GRAFI:
        quote = []
        quoteTempo = []
        for kernel in KERNEL:
            # sequenziale di riferimento: stesso totale per i due kernel
            valori, tempi = lancia(grafo, kernel, "seq", 1, "static")
            print(grafo, kernel, "seq", "triangoli", valori["triangoli"])
            if kernel == KERNEL[0]:
                triangoli = valori["triangoli"]
                rigaGrafo = [grafo, valori["vertici"], valori["archi"], valori["grado medio"],
                             valori["grado massimo"], valori["vicini in avanti massimo"], triangoli,
                             valori["tempo lettura"].split()[0], valori["tempo preparazione"].split()[0]]
            if valori["triangoli"] != triangoli:
                print("ERRORE", grafo, "i due kernel danno totali diversi")
                return
            quote.append(valori["quota vertice max"])
            quoteTempo.append(valori["quota tempo vertice max"])
            for r in range(len(tempi)):
                scriviCampioni.writerow([grafo, kernel, "seq", 1, "-", r + 1, tempi[r]])

            for thread in listaThread:
                for schedule in SCHEDULE:
                    valori, tempi = lancia(grafo, kernel, "omp", thread, schedule)
                    if valori["triangoli"] != triangoli or valori["thread"] != str(thread):
                        print("ERRORE", grafo, kernel, thread, schedule, valori["triangoli"], valori["thread"])
                        return
                    for r in range(len(tempi)):
                        scriviCampioni.writerow([grafo, kernel, "omp", thread, schedule, r + 1, tempi[r]])

                    # lavoro per thread: esecuzione a parte, non cronometrata
                    valori, tempi = lancia(grafo, kernel, "lavoro", thread, schedule)
                    if valori["triangoli"] != triangoli:
                        print("ERRORE", grafo, kernel, thread, schedule, "lavoro", valori["triangoli"])
                        return
                    scriviLavoro.writerow([grafo, kernel, thread, schedule, valori["passi max/media"],
                                           valori["passi max/min"], valori["tempo max/min"]])
                print(grafo, kernel, thread, "thread fatto")
        scriviGrafi.writerow(rigaGrafo + quote + quoteTempo)

    campioni.close()
    lavoro.close()
    grafi.close()


main()
