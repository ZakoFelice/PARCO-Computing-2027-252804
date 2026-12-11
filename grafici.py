# grafici del report da riepilogo.csv e lavoro.csv
# uso: python grafici.py cartella_risultati   (serve matplotlib)
# regole seguite: baseline sull'asse, linea ideale, variabilita',
# marcatori e tratteggi leggibili anche in bianco e nero, thread in scala log2

import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GRAFI = ["ca-GrQc", "ca-CondMat", "ca-AstroPh", "email-Enron", "facebook_combined"]
NOMI = {"ca-GrQc": "ca-GrQc", "ca-CondMat": "ca-CondMat", "ca-AstroPh": "ca-AstroPh",
        "email-Enron": "email-Enron", "facebook_combined": "ego-Facebook"}
KERNEL = "fusione"
# le figure del report sono in inglese
INGLESE = {"fusione": "merge", "binaria": "binary search"}
SCHEDULE_SPEEDUP = ["static", "static,1", "dynamic,16", "guided,16"]
SCHEDULE_LAVORO = ["static", "static,1", "static,16", "dynamic,1", "dynamic,16", "dynamic,64", "guided,16"]
THREAD_LAVORO = 0   # 0 = il numero massimo di thread misurato
STILE = {
    "static":     dict(color="#f47230", marker="^", linestyle="--"),
    "static,1":   dict(color="#00b894", marker="s", linestyle="-."),
    "dynamic,16": dict(color="#257de0", marker="o", linestyle="-"),
    "guided,16":  dict(color="#6a4ce2", marker="D", linestyle=":"),
}
MARCATORI_GRAFI = ["o", "s", "^", "D", "v"]

plt.rcParams.update({"pdf.fonttype": 42, "font.size": 7, "axes.titlesize": 7, "legend.fontsize": 6.5,
                     "axes.spines.top": False, "axes.spines.right": False})


def leggi(percorso):
    with open(percorso) as file:
        return list(csv.DictReader(file))


def grafico_speedup(cartella):
    righe = [r for r in leggi(cartella + "/riepilogo.csv") if r["versione"] == "omp" and r["kernel"] == KERNEL]
    # limite di H3: lo speedup non puo' superare 1 / quota di tempo del vertice piu' lento
    limite = {r["grafo"]: 1 / float(r["quota_tempo_max_" + KERNEL]) for r in leggi(cartella + "/grafi.csv")}
    massimo = max(int(r["thread"]) for r in righe) * 1.1
    fig, assi = plt.subplots(1, len(GRAFI), figsize=(7.16, 2.3), sharey=True)
    for asse, grafo in zip(assi, GRAFI):
        mie = [r for r in righe if r["grafo"] == grafo]
        thread = sorted({int(r["thread"]) for r in mie})
        asse.plot(thread, thread, color="#888780", linestyle=(0, (1, 2)), linewidth=1, label="ideal")
        for schedule in SCHEDULE_SPEEDUP:
            serie = sorted((int(r["thread"]), r) for r in mie if r["schedule"] == schedule)
            x = [t for t, _ in serie]
            y = [float(r["speedup"]) for _, r in serie]
            # barra in basso: speedup calcolato con il 90 percentile invece della mediana
            base = [float(r["speedup"]) * float(r["mediana_s"]) for _, r in serie]
            basso = [y[i] - base[i] / float(r["p90_s"]) for i, (_, r) in enumerate(serie)]
            asse.errorbar(x, y, yerr=[basso, [0] * len(y)], markersize=3, linewidth=1.2,
                          capsize=1.5, label=schedule, **STILE[schedule])
        if limite[grafo] <= massimo:
            asse.axhline(limite[grafo], color="#a32d2d", linestyle=(0, (4, 2)), linewidth=0.9,
                         label="bound 1/q")
        else:
            asse.text(0.04, 0.97, "bound 1/q = %.0f\n(off scale)" % limite[grafo],
                      transform=asse.transAxes, ha="left", va="top", fontsize=6, color="#a32d2d")
        asse.set_ylim(0, massimo)
        asse.set_xscale("log", base=2)
        asse.set_xticks(thread)
        asse.set_xticklabels([str(t) for t in thread])
        asse.set_title(NOMI[grafo] + "\nbaseline: sequential " + INGLESE[mie[0]["baseline"].split()[1]])
        asse.set_xlabel("threads (log$_2$ scale)")
        asse.grid(axis="y", color="#e7e7e7", linewidth=0.6)
    assi[0].set_ylabel("speedup over best sequential")
    # legenda con tutte le voci, anche quella del limite che compare solo in alcuni pannelli
    voci = {}
    for asse in assi:
        for linea, nome in zip(*asse.get_legend_handles_labels()):
            voci[nome] = linea
    fig.legend(voci.values(), voci.keys(), loc="lower center", ncol=len(voci), frameon=False)
    fig.tight_layout(pad=0.3, w_pad=0.6, rect=(0, 0.08, 1, 1))
    fig.savefig(cartella + "/speedup.pdf")
    fig.savefig(cartella + "/speedup.png", dpi=200)


def grafico_lavoro(cartella):
    tutte = leggi(cartella + "/lavoro.csv")
    thread = THREAD_LAVORO
    if thread == 0:
        thread = max(int(r["thread"]) for r in tutte)
    righe = [r for r in tutte if r["kernel"] == KERNEL and int(r["thread"]) == thread]
    fig, asse = plt.subplots(figsize=(3.5, 1.9))
    x = list(range(len(SCHEDULE_LAVORO)))
    for grafo, marcatore in zip(GRAFI, MARCATORI_GRAFI):
        valori = {r["schedule"]: float(r["passi_max_media"]) for r in righe if r["grafo"] == grafo}
        # schedule = categorie: solo marcatori, niente linee che le uniscono
        asse.plot(x, [valori[s] for s in SCHEDULE_LAVORO], marker=marcatore, markersize=4,
                  linestyle="none", label=NOMI[grafo])
    asse.axhline(1, color="#888780", linestyle=(0, (1, 2)), linewidth=1)
    asse.set_yscale("log", base=2)
    asse.set_yticks([1, 2, 4, 8, 16])
    asse.set_yticklabels(["1", "2", "4", "8", "16"])
    asse.set_xticks(x)
    asse.set_xticklabels(SCHEDULE_LAVORO, rotation=30, ha="right")
    asse.set_ylabel("most loaded thread / average\n(estimated steps, log$_2$ scale)")
    asse.set_title(str(thread) + " threads, " + INGLESE[KERNEL] + " kernel (1 = perfect balance)")
    asse.grid(axis="y", color="#e7e7e7", linewidth=0.6)
    asse.legend(frameon=False, ncol=2)
    fig.tight_layout(pad=0.3)
    fig.savefig(cartella + "/sbilanciamento.pdf")
    fig.savefig(cartella + "/sbilanciamento.png", dpi=200)


if len(sys.argv) < 2:
    print("uso: python grafici.py cartella_risultati")
else:
    grafico_speedup(sys.argv[1])
    grafico_lavoro(sys.argv[1])
