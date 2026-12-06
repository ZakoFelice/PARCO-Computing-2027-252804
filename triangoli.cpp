// conteggio triangoli, grafo non orientato
// per ora: lettura archi, pulizia, rinumerazione

#include <algorithm>
#include <cstdio>
#include <cstdlib>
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
// doppioni tolti dopo il sort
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

    sort(archi.begin(), archi.end());
    size_t prima = archi.size();
    archi.erase(unique(archi.begin(), archi.end()), archi.end());
    pulizia.doppioni = prima - archi.size();

    return archi;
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

int main(int argc, char** argv) {
    if (argc < 2) {
        fprintf(stderr, "Uso: %s file_archi.txt\n", argv[0]);
        return 1;
    }

    Pulizia pulizia;
    vector<Arco> archi = leggiArchi(argv[1], pulizia);
    int numVertici = rinumera(archi);

    printf("righe lette: %ld\n", pulizia.righeLette);
    printf("cappi tolti: %ld\n", pulizia.cappi);
    printf("doppioni tolti: %ld\n", pulizia.doppioni);
    printf("archi: %zu\n", archi.size());
    printf("vertici: %d\n", numVertici);
    return 0;
}
