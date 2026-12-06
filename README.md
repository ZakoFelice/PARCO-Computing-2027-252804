# PARCO-Computing-2027-252804

Deliverable 1 di Introduction to Parallel Computing (UniTN, a.a. 2026–2027): conteggio dei triangoli in un grafo non orientato.

Per ora il programma legge una lista di archi (un arco `u v` per riga, come nei file SNAP), toglie cappi e archi doppi, rinumera i vertici da 0 a n−1 e stampa quanti archi e vertici restano.

## Build

- Linux: `make` (serve `g++` con OpenMP).
- macOS: `brew install libomp`, poi `make`.

## Uso

```
./triangoli grafo.txt
```
