# PARCO-Computing-2027-252804

Deliverable 1 di Introduction to Parallel Computing (UniTN, a.a. 2026–2027): conteggio esatto dei triangoli in un grafo non orientato.

## Build

- Linux: `make` (serve `g++` con OpenMP).
- macOS: `brew install libomp`, poi `make`.

## Grafi

* https://snap.stanford.edu/data/ca-GrQc.txt.gz (48260 triangoli)
* https://snap.stanford.edu/data/ca-CondMat.txt.gz (173361 triangoli)
* https://snap.stanford.edu/data/ca-AstroPh.txt.gz (1351441 triangoli)
* https://snap.stanford.edu/data/email-Enron.txt.gz (727044 triangoli)
* https://snap.stanford.edu/data/facebook_combined.txt.gz (1612010 triangoli)

## Uso

```
./triangoli grafo.txt [fusione|binaria] [seq|omp|lavoro] [ripetizioni]
```

## Test

```
make test
```

## Misure

`misura.py` legge i grafi decompressi da `grafi/` e imposta `OMP_NUM_THREADS`, `OMP_SCHEDULE`, `OMP_PLACES=cores`, `OMP_PROC_BIND=close`, `OMP_DYNAMIC=false` e `OMP_WAIT_POLICY=active`. Flag di compilazione: `-O2 -std=c++17 -Wall -Wextra -fopenmp` su Linux; su macOS `clang++` con `-Xpreprocessor -fopenmp` e `libomp` di Homebrew (vedi `Makefile`).

Dalla cartella della repo (la cartella dei risultati viene sovrascritta):

```
python3 misura.py risultati/mac
python3 riepilogo.py risultati/mac
```

## Grafici

Serve matplotlib:

```
python3 -m venv ~/venv-parco
~/venv-parco/bin/pip install matplotlib
~/venv-parco/bin/python grafici.py risultati/mac
```
