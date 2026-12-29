#!/bin/sh
set -eu
mkdir -p build
java -m jdk.compiler/com.sun.tools.javac.Main -d build src/*.java tests/SolverTest.java
output=$(java -cp build SolverTest)
echo "$output" | grep -q 'Stable matching? No'
for size in 5 100 1000 2000; do
    output=$(printf 'L\nschools%s.txt\nstudents%s.txt\nM\nD\nX\nQ\n' "$size" "$size" | java -cp build Pro5_prasadd5)
    test "$(echo "$output" | grep -c 'Stable matching? Yes')" = 4
    test "$(echo "$output" | grep -c "^$size matches made")" = 2
    echo "Both proposal directions passed ($size students)"
done
