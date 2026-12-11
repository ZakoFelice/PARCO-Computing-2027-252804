# Conteggio dei triangoli con OpenMP

Deliverable 1 del corso *Introduction to Parallel Computing* (UniTN, a.a. 2026/2027) — Leopoldo Pedron, matricola 252804.

Il programma `triangoli` conta in modo esatto i triangoli di un grafo non orientato semplice. Gli archi vengono letti da un file testuale, ripuliti da cappi e duplicati e rinumerati da 0; da qui si costruisce una CSR che per ogni vertice $u$ tiene solo i vicini in avanti $N^+(u)=\{v : v>u\}$. Ogni triangolo si conta una volta sola, dall'arco $(u,v)$, intersecando $N^+(u)$ con $N^+(v)$: due kernel sono disponibili, fusione di liste ordinate (costo $|N^+(u)|+|N^+(v)|$) e ricerca binaria (costo $\min\cdot\log\max$). Il conteggio parallelo è un `omp for` con `schedule(runtime)` e `reduction`, cronometrato dentro la regione parallela fra due barriere.

## Compilazione e test

```
make          # Linux: g++ -fopenmp;  macOS: brew install libomp (vedi Makefile)
make test     # verifica.sh: grafi di prova, entrambi i kernel, seq/omp/lavoro
```

## Grafi in ingresso

Cinque grafi SNAP, decompressi nella cartella `grafi/` (l'ultima colonna è il conteggio atteso, controllato dalle misure):

| grafo | file | triangoli |
|---|---|---|
| ca-GrQc | `https://snap.stanford.edu/data/ca-GrQc.txt.gz` | 48 260 |
| ca-CondMat | `https://snap.stanford.edu/data/ca-CondMat.txt.gz` | 173 361 |
| ca-AstroPh | `https://snap.stanford.edu/data/ca-AstroPh.txt.gz` | 1 351 441 |
| email-Enron | `https://snap.stanford.edu/data/email-Enron.txt.gz` | 727 044 |
| facebook_combined | `https://snap.stanford.edu/data/facebook_combined.txt.gz` | 1 612 010 |

## Esecuzione

```
./triangoli grafo.txt [fusione|binaria] [seq|omp|lavoro] [ripetizioni]
```

- `fusione` (default) o `binaria`: il kernel di intersezione.
- `seq`, `omp` o `lavoro`: sequenziale, parallelo cronometrato, oppure una esecuzione non cronometrata che stampa il lavoro per thread (vertici, passi stimati, tempi) per studiare lo sbilanciamento.
- `ripetizioni`: misure dopo un riscaldamento non contato (default 5; le misure del report usano 10).

L'ambiente OpenMP lo imposta `misura.py`: `OMP_NUM_THREADS`, `OMP_SCHEDULE`, `OMP_PLACES=cores`, `OMP_PROC_BIND=close`, `OMP_DYNAMIC=false`, `OMP_WAIT_POLICY=active` (l'attesa attiva evita che il tempo misuri il risveglio dei thread alle barriere).

## Misure e dati del report

Dalla cartella della repo (la cartella dei risultati viene sovrascritta):

```
python3 misura.py risultati/mac             # misure complete + setup.txt + grafi.csv
python3 riepilogo.py risultati/mac          # mediana, p90, speedup, efficienza -> riepilogo.csv
```

`misura.py` controlla che i due kernel diano sempre lo stesso totale e che il numero di thread richiesti venga rispettato, altrimenti si ferma.

## Cluster

Con la VPN dell'università:

```
ssh <utente>@hpc3-login.unitn.it
git clone https://github.com/ZakoFelice/PARCO-Computing-2027-252804.git
cd PARCO-Computing-2027-252804
```

Copiare i grafi decompressi in `grafi/`, guardare i core di un nodo con `pbsnodes -aS` e allineare `ncpus`, `ompthreads` e `THREAD` in `misura_cluster.pbs`, poi:

```
qsub misura_cluster.pbs
qstat -u $USER
```

Lo script compila, passa i test, misura e riassume; i dati finiscono in `risultati/cluster/`. I grafici si generano poi con `grafici.py` su una macchina con matplotlib.

## Grafici e tabelle del report

Serve matplotlib (in un venv separato):

```
python3 -m venv ~/venv-parco
~/venv-parco/bin/pip install matplotlib
~/venv-parco/bin/python grafici.py risultati/cluster     # speedup.pdf, sbilanciamento.pdf
python3 tabelle.py risultati/cluster                     # tabella_grafi.tex, tabella_chunk_kernel.tex
```

Il report è `report/pedron-252804-D1.tex` (IEEEtran, 4 pagine + riferimenti): si compila due volte con `pdflatex` dalla cartella `report/`. Figure e tabelle del report vengono da `risultati/cluster`; `risultati/mac` contiene le misure di confronto sul portatile.

I file `setup.txt` riportano l'hash locale `0166532`, precedente alla pubblicazione della repo: il codice di conteggio e di misura è identico a quello della revisione citata nel report.