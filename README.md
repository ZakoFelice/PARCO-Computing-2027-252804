# PARCO-Computing-2027-252804

Deliverable 1 di Introduction to Parallel Computing (UniTN, a.a. 2026–2027): conteggio esatto dei triangoli in un grafo non orientato.

## Build

- Linux: `make` (serve `g++` con OpenMP).
- macOS: `brew install libomp`, poi `make`.

## Uso

```
./triangoli grafo.txt [fusione|binaria] [seq|omp|lavoro] [ripetizioni]
```

## Test

```
make test
```
