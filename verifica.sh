#!/bin/sh
# conta i triangoli dei grafi di prova con i due kernel,
# in sequenziale, con openmp e in modalita lavoro (3 thread, dynamic,1)
# set -e: si ferma al primo grep che non trova il valore atteso
set -e

export OMP_NUM_THREADS=3
export OMP_SCHEDULE="dynamic,1"

for k in fusione binaria
do
    for v in seq omp lavoro
    do
        echo "kernel $k, versione $v"
        ./triangoli test/amicizie.txt $k $v       | grep "triangoli: 1$"
        ./triangoli test/k4.txt $k $v             | grep "triangoli: 4$"
        ./triangoli test/doppioni-cappi.txt $k $v | grep "triangoli: 1$"
        ./triangoli test/id-sparsi.txt $k $v      | grep "triangoli: 1$"
    done
done

echo "test ok"
