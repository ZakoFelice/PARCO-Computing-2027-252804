// conteggio triangoli, grafo non orientato
// lettura archi, pulizia, rinumerazione, csr, conteggio seq e openmp

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <omp.h>
#include <string>
#include <utility>
#include <vector>

using namespace std;

typedef pair<int, int> Arco;

struct Pulizia {
    long righeLette = 0;
    long cappi = 0;
    long doppioni = 0;
};

// arco sempre (min, max): (3,1) e (1,3) diventano uguali
vector<Arco> leggiArchi(const char* nomeFile, Pulizia& pulizia) {
    FILE* file = fopen(nomeFile, "r");
    if (file == NULL) {
        fprintf(stderr, "Non riesco ad aprire %s\n", nomeFile);
        exit(1);
    }

    vector<Arco> archi;
    char riga[256];
    while (fgets(riga, sizeof(riga), file) != NULL) {
        int u, v;
        if (sscanf(riga, "%d %d", &u, &v) != 2) {
            continue;
        }
        pulizia.righeLette++;

        if (u == v) {
            pulizia.cappi++;
            continue;
        }
        if (u > v) {
            swap(u, v);
        }
        archi.push_back(Arco(u, v));
    }
    fclose(file);
    return archi;
}

// dopo il sort i doppioni sono vicini e unique li toglie
void togliDoppioni(vector<Arco>& archi, Pulizia& pulizia) {
    sort(archi.begin(), archi.end());
    size_t prima = archi.size();
    archi.erase(unique(archi.begin(), archi.end()), archi.end());
    pulizia.doppioni = prima - archi.size();
}

// id snap con buchi -> rinumero 0..n-1
// nuovo id = posizione nell'elenco ordinato, l'ordine resta uguale
int rinumera(vector<Arco>& archi) {
    vector<int> id;
    for (const Arco& a : archi) {
        id.push_back(a.first);
        id.push_back(a.second);
    }
    sort(id.begin(), id.end());
    id.erase(unique(id.begin(), id.end()), id.end());

    for (Arco& a : archi) {
        a.first = lower_bound(id.begin(), id.end(), a.first) - id.begin();
        a.second = lower_bound(id.begin(), id.end(), a.second) - id.begin();
    }
    return id.size();
}

// csr: per ogni u solo i vicini con id maggiore
struct CSR {
    int numVertici = 0;
    vector<int> inizio;  // numVertici + 1 elementi
    vector<int> vicini;  // un elemento per arco
};

// archi gia' ordinati per (u, v): basta contare e fare il prefix-sum
CSR costruisciCSR(const vector<Arco>& archi, int numVertici) {
    CSR g;
    g.numVertici = numVertici;

    vector<int> grado(numVertici, 0);
    for (const Arco& a : archi) {
        grado[a.first]++;
    }

    // prefix-sum esclusivo
    g.inizio.resize(numVertici + 1);
    g.inizio[0] = 0;
    for (int i = 0; i < numVertici; i++) {
        g.inizio[i + 1] = g.inizio[i] + grado[i];
    }

    g.vicini.resize(archi.size());
    for (size_t k = 0; k < archi.size(); k++) {
        g.vicini[k] = archi[k].second;
    }
    return g;
}

// statistiche dei gradi per la tabella dei grafi
// grado = vicini in avanti + vicini all'indietro
void stampaGradi(const CSR& g) {
    vector<int> grado(g.numVertici, 0);
    int maxAvanti = 0;
    for (int u = 0; u < g.numVertici; u++) {
        int avanti = g.inizio[u + 1] - g.inizio[u];
        grado[u] += avanti;
        maxAvanti = max(maxAvanti, avanti);
        for (int k = g.inizio[u]; k < g.inizio[u + 1]; k++) {
            grado[g.vicini[k]]++;
        }
    }
    int maxGrado = 0;
    for (int u = 0; u < g.numVertici; u++) {
        maxGrado = max(maxGrado, grado[u]);
    }
    double medio = 2.0 * g.vicini.size() / g.numVertici;
    printf("grado medio: %.2f\n", medio);
    printf("grado massimo: %d\n", maxGrado);
    printf("vicini in avanti massimo: %d\n", maxAvanti);
}

// fusione: due indici sulle liste ordinate, avanza quello col valore piu' piccolo
int comuniFusione(const CSR& g, int u, int v) {
    int i = g.inizio[u], fineU = g.inizio[u + 1];
    int j = g.inizio[v], fineV = g.inizio[v + 1];
    int comuni = 0;
    while (i < fineU && j < fineV) {
        if (g.vicini[i] < g.vicini[j]) {
            i++;
        } else if (g.vicini[i] > g.vicini[j]) {
            j++;
        } else {
            comuni++;
            i++;
            j++;
        }
    }
    return comuni;
}


bool cercaBinaria(const int* a, int n, int chiave) {
    int lo = 0, hi = n - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] == chiave) {
            return true;
        } else if (a[mid] < chiave) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return false;
}

// ogni elemento della lista piu' corta cercato nella piu' lunga
int comuniBinaria(const CSR& g, int u, int v) {
    int lungU = g.inizio[u + 1] - g.inizio[u];
    int lungV = g.inizio[v + 1] - g.inizio[v];
    if (lungU > lungV) {
        swap(u, v);
        swap(lungU, lungV);
    }
    const int* corta = &g.vicini[g.inizio[u]];
    const int* lunga = &g.vicini[g.inizio[v]];

    int comuni = 0;
    for (int i = 0; i < lungU; i++) {
        if (cercaBinaria(lunga, lungV, corta[i])) {
            comuni++;
        }
    }
    return comuni;
}

// per ogni arco orientato (u, v): quanti vicini in comune hanno N+(u) e N+(v)
// ogni triangolo u < v < w si conta una volta sola, dall'arco (u, v)
long contaSequenziale(const CSR& g, bool binaria) {
    long totale = 0;
    for (int u = 0; u < g.numVertici; u++) {
        for (int k = g.inizio[u]; k < g.inizio[u + 1]; k++) {
            int v = g.vicini[k];
            if (binaria) {
                totale += comuniBinaria(g, u, v);
            } else {
                totale += comuniFusione(g, u, v);
            }
        }
    }
    return totale;
}

// stesso ciclo, vertici divisi fra i thread
// g condiviso in sola lettura, k e v privati, totale con reduction
// schedule letta da OMP_SCHEDULE
long contaParallelo(const CSR& g, bool binaria) {
    long totale = 0;
    #pragma omp parallel for reduction(+:totale) schedule(runtime)
    for (int u = 0; u < g.numVertici; u++) {
        for (int k = g.inizio[u]; k < g.inizio[u + 1]; k++) {
            int v = g.vicini[k];
            if (binaria) {
                totale += comuniBinaria(g, u, v);
            } else {
                totale += comuniFusione(g, u, v);
            }
        }
    }
    return totale;
}

// passi ricerca binaria: floor(log2 n) + 1
int passiRicerca(int n) {
    int passi = 0;
    while (n > 0) {
        n = n / 2;
        passi++;
    }
    return passi;
}

// lavoro per thread: vertici, passi stimati, tempo
// contatori locali scritti una volta alla fine (false sharing)
long misuraLavoro(const CSR& g, bool binaria) {
    int maxThread = omp_get_max_threads();
    vector<long> verticiThread(maxThread, 0);
    vector<long> passiThread(maxThread, 0);
    vector<double> tempoThread(maxThread, 0.0);
    int numThread = 1;
    long totale = 0;

    #pragma omp parallel reduction(+:totale)
    {
        int id = omp_get_thread_num();
        #pragma omp single
        numThread = omp_get_num_threads();

        long mieiVertici = 0, mieiPassi = 0;
        double inizio = omp_get_wtime();

        // nowait: ognuno ferma il suo tempo appena finisce
        #pragma omp for schedule(runtime) nowait
        for (int u = 0; u < g.numVertici; u++) {
            mieiVertici++;
            int lungU = g.inizio[u + 1] - g.inizio[u];
            for (int k = g.inizio[u]; k < g.inizio[u + 1]; k++) {
                int v = g.vicini[k];
                int lungV = g.inizio[v + 1] - g.inizio[v];
                if (binaria) {
                    totale += comuniBinaria(g, u, v);
                    mieiPassi += (long)min(lungU, lungV) * passiRicerca(max(lungU, lungV));
                } else {
                    totale += comuniFusione(g, u, v);
                    mieiPassi += lungU + lungV;
                }
            }
        }

        tempoThread[id] = omp_get_wtime() - inizio;
        verticiThread[id] = mieiVertici;
        passiThread[id] = mieiPassi;
    }

    long passiMax = 0, passiMin = passiThread[0], passiSomma = 0;
    double tempoMax = 0, tempoMin = tempoThread[0];
    for (int t = 0; t < numThread; t++) {
        printf("thread %d: vertici %ld, passi %ld, tempo %.9f s\n",
               t, verticiThread[t], passiThread[t], tempoThread[t]);
        passiMax = max(passiMax, passiThread[t]);
        passiMin = min(passiMin, passiThread[t]);
        passiSomma += passiThread[t];
        tempoMax = max(tempoMax, tempoThread[t]);
        tempoMin = min(tempoMin, tempoThread[t]);
    }
    double passiMedia = (double)passiSomma / numThread;
    printf("thread effettivi: %d\n", numThread);
    printf("passi totali: %ld\n", passiSomma);
    printf("passi max/media: %.3f\n", passiMax / passiMedia);
    printf("passi max/min: %.3f\n", (double)passiMax / passiMin);
    printf("tempo max/min: %.3f\n", tempoMax / tempoMin);
    return totale;
}

long conta(const CSR& g, bool binaria, bool parallelo) {
    if (parallelo) {
        return contaParallelo(g, binaria);
    }
    return contaSequenziale(g, binaria);
}

// thread della squadra, letti dentro una regione parallela
int threadEffettivi() {
    int numThread = 1;
    #pragma omp parallel
    {
        #pragma omp single
        numThread = omp_get_num_threads();
    }
    return numThread;
}

// schedule letta da OMP_SCHEDULE
string nomeSchedule() {
    omp_sched_t tipo;
    int chunk;
    omp_get_schedule(&tipo, &chunk);
    string nome = "altro";
    if (tipo == omp_sched_static) {
        nome = "static";
    } else if (tipo == omp_sched_dynamic) {
        nome = "dynamic";
    } else if (tipo == omp_sched_guided) {
        nome = "guided";
    } else if (tipo == omp_sched_auto) {
        nome = "auto";
    }
    return nome + "," + to_string(chunk);
}

int main(int argc, char** argv) {
    if (argc < 2) {
        fprintf(stderr, "Uso: %s file_archi.txt [fusione|binaria] [seq|omp|lavoro] [ripetizioni]\n", argv[0]);
        return 1;
    }
    string kernel = "fusione";
    if (argc >= 3) {
        kernel = argv[2];
    }
    if (kernel != "fusione" && kernel != "binaria") {
        fprintf(stderr, "Kernel sconosciuto: %s (fusione o binaria)\n", kernel.c_str());
        return 1;
    }
    string versione = "omp";
    if (argc >= 4) {
        versione = argv[3];
    }
    if (versione != "seq" && versione != "omp" && versione != "lavoro") {
        fprintf(stderr, "Versione sconosciuta: %s (seq, omp o lavoro)\n", versione.c_str());
        return 1;
    }
    int ripetizioni = 5;
    if (argc >= 5) {
        ripetizioni = atoi(argv[4]);
    }
    bool binaria = (kernel == "binaria");
    bool parallelo = (versione != "seq");

    // lettura del file (i/o) e preparazione cronometrate a parte
    double t0 = omp_get_wtime();
    Pulizia pulizia;
    vector<Arco> archi = leggiArchi(argv[1], pulizia);
    double tempoLettura = omp_get_wtime() - t0;

    t0 = omp_get_wtime();
    togliDoppioni(archi, pulizia);
    int numVertici = rinumera(archi);
    CSR g = costruisciCSR(archi, numVertici);
    double tempoPreparazione = omp_get_wtime() - t0;

    if (g.inizio[numVertici] != (int)archi.size()) {
        fprintf(stderr, "CSR sbagliato: inizio[n] diverso dal numero di archi\n");
        return 1;
    }

    printf("righe lette: %ld\n", pulizia.righeLette);
    printf("cappi tolti: %ld\n", pulizia.cappi);
    printf("doppioni tolti: %ld\n", pulizia.doppioni);
    printf("archi: %zu\n", archi.size());
    printf("vertici: %d\n", numVertici);
    stampaGradi(g);
    printf("kernel: %s\n", kernel.c_str());
    printf("versione: %s\n", versione.c_str());
    if (parallelo) {
        printf("thread: %d\n", threadEffettivi());
        printf("schedule: %s\n", nomeSchedule().c_str());
    }
    printf("risoluzione timer: %.1e s\n", omp_get_wtick());
    printf("tempo lettura: %.9f s\n", tempoLettura);
    printf("tempo preparazione: %.9f s\n", tempoPreparazione);

    // lavoro per thread: esecuzione a parte, non cronometrata
    if (versione == "lavoro") {
        long triangoli = misuraLavoro(g, binaria);
        printf("triangoli: %ld\n", triangoli);
        return 0;
    }

    // un riscaldamento non contato
    long triangoli = conta(g, binaria, parallelo);
    for (int r = 1; r <= ripetizioni; r++) {
        t0 = omp_get_wtime();
        long risultato = conta(g, binaria, parallelo);
        double tempo = omp_get_wtime() - t0;

        if (risultato != triangoli) {
            fprintf(stderr, "Conteggio diverso alla ripetizione %d\n", r);
            return 1;
        }
        printf("tempo conteggio %d: %.9f s\n", r, tempo);
    }

    printf("triangoli: %ld\n", triangoli);
    return 0;
}
