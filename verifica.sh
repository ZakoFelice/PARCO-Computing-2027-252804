#!/bin/sh
# conta i triangoli dei grafi di prova con i due kernel
# set -e: si ferma al primo grep che non trova il valore atteso
set -e

for k in fusione binaria
do
    echo "kernel $k"
    ./triangoli test/amicizie.txt $k       | grep "triangoli: 1$"
    ./triangoli test/k4.txt $k             | grep "triangoli: 4$"
    ./triangoli test/doppioni-cappi.txt $k | grep "triangoli: 1$"
    ./triangoli test/id-sparsi.txt $k      | grep "triangoli: 1$"
done

echo "test ok"
