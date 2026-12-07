# PARCO-Computing-2027-252804

Deliverable 1 di Introduction to Parallel Computing (UniTN, a.a. 2026–2027): conteggio esatto dei triangoli in un grafo non orientato.

## Build

- Linux: `make` (serve `g++` con OpenMP).
- macOS: `brew install libomp`, poi `make`.

## Grafi

* https://snap.stanford.edu/data/ca-GrQc.txt.gz
* https://snap.stanford.edu/data/ca-CondMat.txt.gz
* https://snap.stanford.edu/data/ca-AstroPh.txt.gz
* https://snap.stanford.edu/data/email-Enron.txt.gz
* https://snap.stanford.edu/data/facebook_combined.txt.gz

## Uso

```
./triangoli grafo.txt [fusione|binaria] [seq|omp|lavoro] [ripetizioni]
```

## Test

```
make test
```
