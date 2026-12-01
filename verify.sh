#!/bin/sh
# Rebuild every certificate from the text sources in evidence/, compare its SHA-256 with the value
# pinned below, check the rebuilt files with the separately written checker, and run the formal design
# checks.  No certificate file is distributed; the pinned digests identify the bytes of the original computation.
#
#   sh verify.sh full     everything, including the full row Gram of the three large matrices
#   sh verify.sh quick    everything except the full row Gram of the three large matrices
#
# Normally run through `make verify` or `make verify-quick`, which compile the three C++ programs into
# build/ and pass PY, a Python 3 interpreter with numpy.  Every process runs on one thread under a
# 60-second CPU limit (ulimit -t 60); the large steps are split into pieces to fit.  Outputs are kept in
# build/verify/ (about 190 MB, mostly the three packed matrices).
set -eu
mode=${1:-full}
case $mode in full | quick) ;; *) echo "usage: sh verify.sh full|quick" >&2; exit 2 ;; esac
PY=${PY:?set PY to a Python 3 interpreter with numpy, e.g. make verify PY=/path/to/python}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -t 60
E=evidence
B=build
out=build/verify
mkdir -p build/verify/rebuilt build/verify/controls
: > "$out/cpu.tsv"

sha256() {
    if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | cut -d' ' -f1
    else sha256sum "$1" | cut -d' ' -f1; fi
}
pin() {  # pin FILE SHA256 LABEL
    actual=$(sha256 "$1")
    if [ "$actual" != "$2" ]; then echo "SHA-256 MISMATCH for $1: $actual, expected $2" >&2; exit 1; fi
    echo "MATCH $3 sha256=$actual"
}
run() {  # run LABEL CMD...: run CMD, show its output, record user+sys CPU seconds
    label=$1; shift
    if [ -x /usr/bin/time ]; then
        if /usr/bin/time -p "$@" > "$out/last.out" 2> "$out/last.err"; then :; else
            cat "$out/last.out"; cat "$out/last.err" >&2; echo "FAIL $label" >&2; exit 1
        fi
        cpu=$(awk '/^user /{u=$2} /^sys /{s=$2} END{printf "%.2f", u+s}' "$out/last.err")
    else
        "$@" > "$out/last.out" || { cat "$out/last.out"; echo "FAIL $label" >&2; exit 1; }
        cpu=NA
    fi
    cat "$out/last.out"
    printf '%s\t%s\n' "$cpu" "$label" >> "$out/cpu.tsv"
    echo "CPU $cpu s  $label"
}
expect() {  # expect PATTERN: the last output must contain the fixed string PATTERN
    grep -Fq "$1" "$out/last.out" || { echo "EXPECTED OUTPUT MISSING: $1" >&2; exit 1; }
}
must_fail() {  # must_fail LABEL CMD...: a deliberately corrupted input must be rejected
    label=$1; shift
    if "$@" > "$out/last.out" 2>&1; then cat "$out/last.out"; echo "NOT REJECTED: $label" >&2; exit 1; fi
    echo "REJECTED as required: $label ($(tail -n 1 "$out/last.out"))"
}

echo "== 0. Input data"
pin $E/wt23.txt cb189495d3b4feb7a491ba6c4cad6ed84ed0f7544b7ff7484d101ee4268f6a2e "wt23.txt (order-4792 release)"

echo "== 1. Formal design checks"
run "design: Golay-tiled, 10 values of h" "$PY" $E/check_designs.py golay 1 2 4 8 10 16 20 26 32 40
[ "$(grep -c '^PASS golay' "$out/last.out")" = 10 ] || { echo "expected 10 PASS lines" >&2; exit 1; }
run "design: length 7, x1 = x2" "$PY" $E/check_designs.py t7
expect "PASS t7"
run "design: negative controls" "$PY" $E/check_designs.py controls
[ "$(grep -c '^PASS control' "$out/last.out")" = 4 ] || { echo "expected 4 PASS control lines" >&2; exit 1; }

echo "== 2. Williamson-type quadruples with two equal members"
for q in 5 9 13 17 37; do
    run "Seberry-Yamada Cor. 8.7, q = $q" "$PY" $E/wt_seberry_yamada.py 87 $q
    expect "RESULT ok: w = $((q + 2)), X3 = X4 exactly"
done
run "Seberry-Yamada Cor. 8.9, q = 5" "$PY" $E/wt_seberry_yamada.py 89 5
expect "RESULT ok: w = 11, X3 = X4 exactly"
must_fail "Seberry-Yamada q = 13 with one pair of U3 flipped" "$PY" $E/wt_seberry_yamada.py 87 13 flipQ
must_fail "Seberry-Yamada q = 13 with the X1 border sign changed" "$PY" $E/wt_seberry_yamada.py 87 13 border
run "Miyamoto q = 113 (rebuild wt113.txt)" "$PY" $E/wt_miyamoto.py 113 13 build/verify/rebuilt/wt113.txt
expect "pairs equal up to sign: [(3, 4)]"
pin build/verify/rebuilt/wt113.txt 6d1856c4ac2e257483933833b563aad667e9cc97b969300850c31a60047fb0f8 "rebuilt wt113.txt"
must_fail "Miyamoto q = 113 with H corrupted" "$PY" $E/wt_miyamoto.py 113 13 build/verify/controls/bad.txt H
must_fail "Miyamoto q = 113 with the X1 corner corrupted" "$PY" $E/wt_miyamoto.py 113 13 build/verify/controls/bad.txt corner

echo "== 3. Small end-to-end controls"
# Width 1 (W1 = W2 = W3 = W4 = [1]): h = 1, 2, 8 give H(88), H(152), H(536).
for spec in "1 10 11 88 347961d05cd90c3efd3b0cbbafdab6b1143e38e0735052fc0fcc741e1b2dff31 fc2394c89d33aff851d93f133886f7f028cddd873ef06cee7245a71b4419a3cb" \
            "2 18 19 152 185d03968a4ed3a12a248d081100fe048774638cedcfe847220ff20bc5ad344d 2aa4d1004020e9db84e069a056ae7b517622ee34a68abf6129e8ad899b40c414" \
            "8 66 67 536 65fce8518160c55a0a31d9b3f4617129829006b55ad548a144478a86d2f33180 5c0fc0d5be85f1ff0b2765f6b2aa52953795d7c0d293535306473b5e9e8fd4dc"; do
    set -- $spec
    h=$1 N=$2 m=$3 n=$4 shsha=$5 hsha=$6
    run "width 1, h = $h: SH($N, SP2)" "$PY" $E/build_sp2_golay.py $h 1 build/verify/controls/sh$N.sp2
    pin build/verify/controls/sh$N.sp2 $shsha "width-1 sh$N.sp2"
    run "width 1, h = $h: verify SH($N, SP2)" $B/verify_big sp2 build/verify/controls/sh$N.sp2
    expect "SH($N, SP2) verified"
    run "width 1, h = $h: Theorem 1 -> H($n)" $B/theorem_stream build/verify/controls/sh$N.sp2 $m build/verify/controls/H$n.packed
    pin build/verify/controls/H$n.packed $hsha "width-1 H$n.packed"
    run "width 1, h = $h: full Gram of H($n)" $B/verify_big packed build/verify/controls/H$n.packed $n 0 $n
    expect "each at distance $((n / 2))"
done
# Turyn width w = 7 (q = 13) at h = 1: SH(70, SP2) and H(568), as in the original computation.
run "Turyn q = 13, h = 1: SH(70, SP2)" "$PY" $E/build_sp2_golay.py 1 13 build/verify/controls/sh70.sp2
pin build/verify/controls/sh70.sp2 b77381db45e1e797527a9309d664126f7f15d836bd147329d9d3cc520112dedb "control sh70.sp2"
run "Turyn q = 13, h = 1: verify SH(70, SP2)" $B/verify_big sp2 build/verify/controls/sh70.sp2
expect "SH(70, SP2) verified"
run "Turyn q = 13, h = 1: Theorem 1 -> H(568)" $B/theorem_stream build/verify/controls/sh70.sp2 71 build/verify/controls/H568.packed
pin build/verify/controls/H568.packed de465204bfd71fb3e3fea86da31dc50a4fa33d423c47c405da679ec1337c9e6e "control H568.packed"
run "Turyn q = 13, h = 1: full Gram of H(568)" $B/verify_big packed build/verify/controls/H568.packed 568 0 568
expect "each at distance 284"
# Corruptions that the verifier must reject.
cp build/verify/controls/H152.packed build/verify/controls/H152-corrupt.packed
printf '\125' | dd of=build/verify/controls/H152-corrupt.packed bs=1 seek=1000 conv=notrunc 2>/dev/null
if cmp -s build/verify/controls/H152.packed build/verify/controls/H152-corrupt.packed; then echo "corruption had no effect" >&2; exit 1; fi
must_fail "H(152) with byte 1000 overwritten" $B/verify_big packed build/verify/controls/H152-corrupt.packed 152 0 152
sed '4s/^\(.....\)4/\15/' build/verify/controls/sh18.sp2 > build/verify/controls/sh18-corrupt.sp2
if cmp -s build/verify/controls/sh18.sp2 build/verify/controls/sh18-corrupt.sp2; then echo "corruption had no effect" >&2; exit 1; fi
must_fail "SH(18, SP2) with one digit changed" $B/verify_big sp2 build/verify/controls/sh18-corrupt.sp2
# Regression: the order-4792 release's sh598.sp2 from its wt23.txt.
run "regression: SH(598, SP2) of the order-4792 release" $B/build_sp2_general $E/wt23.txt build/verify/controls/sh598.sp2
pin build/verify/controls/sh598.sp2 a7e2e4ce8b817cb281c8cd95268939d64242177e78923714134c66ac508ce217 "sh598.sp2 of the order-4792 release"

echo "== 4. H(20344): Golay h = 10, Turyn q = 61 (w = 31), skew Paley C(2544)"
run "SH(2542, SP2): build" "$PY" $E/build_sp2_golay.py 10 61 build/verify/rebuilt/sh2542.sp2
pin build/verify/rebuilt/sh2542.sp2 271348cbf82c66ac27b74eeac8da0300ea6cc73412886d8d6aab722a065ee650 "rebuilt sh2542.sp2"
run "SH(2542, SP2): separately written checker" $B/verify_big sp2 build/verify/rebuilt/sh2542.sp2
expect "SH(2542, SP2) verified, M M^T = 2542 I"
for k in 0 1 2; do
    run "H(20344): Theorem 1, piece $k of 3" $B/theorem_stream build/verify/rebuilt/sh2542.sp2 2543 build/verify/rebuilt/H20344.part$k $k 3
done
cat build/verify/rebuilt/H20344.part0 build/verify/rebuilt/H20344.part1 build/verify/rebuilt/H20344.part2 > build/verify/rebuilt/H20344.packed
rm -f build/verify/rebuilt/H20344.part0 build/verify/rebuilt/H20344.part1 build/verify/rebuilt/H20344.part2
pin build/verify/rebuilt/H20344.packed 961a4d6444cfd3ac44809cf4deb4c7164cb3fe8896a8ea1780fbdcc51db3f4d8 "rebuilt H20344.packed"

echo "== 5. H(21496): Golay h = 4, Turyn q = 157 (w = 79), skew Paley C(2688)"
run "SH(2686, SP2): build" "$PY" $E/build_sp2_golay.py 4 157 build/verify/rebuilt/sh2686.sp2
pin build/verify/rebuilt/sh2686.sp2 e6566b63775813896e5e62781906e327ce7f2181a9e11bda57a5f25c2b23938c "rebuilt sh2686.sp2"
run "SH(2686, SP2): separately written checker" $B/verify_big sp2 build/verify/rebuilt/sh2686.sp2
expect "SH(2686, SP2) verified, M M^T = 2686 I"
for k in 0 1 2; do
    run "H(21496): Theorem 1, piece $k of 3" $B/theorem_stream build/verify/rebuilt/sh2686.sp2 2687 build/verify/rebuilt/H21496.part$k $k 3
done
cat build/verify/rebuilt/H21496.part0 build/verify/rebuilt/H21496.part1 build/verify/rebuilt/H21496.part2 > build/verify/rebuilt/H21496.packed
rm -f build/verify/rebuilt/H21496.part0 build/verify/rebuilt/H21496.part1 build/verify/rebuilt/H21496.part2
pin build/verify/rebuilt/H21496.packed 73f7edabdb079c87c805309b3e6540ab888341cf9943d0e475d24112d406cb94 "rebuilt H21496.packed"

echo "== 6. H(23512): Miyamoto q = 113 (X3 = X4), length-13 design, skew Paley C(2940)"
run "SH(2938, SP2): build" $B/build_sp2_general build/verify/rebuilt/wt113.txt build/verify/rebuilt/sh2938.sp2
pin build/verify/rebuilt/sh2938.sp2 2fb1ea4aa8bac9cb478435615f66997a55e75ac88c8ca151325ec5a9dc194e98 "rebuilt sh2938.sp2"
run "SH(2938, SP2): separately written checker" $B/verify_big sp2 build/verify/rebuilt/sh2938.sp2
expect "SH(2938, SP2) verified, M M^T = 2938 I"
for k in 0 1 2 3; do
    run "H(23512): Theorem 1, piece $k of 4" $B/theorem_stream build/verify/rebuilt/sh2938.sp2 2939 build/verify/rebuilt/H23512.part$k $k 4
done
cat build/verify/rebuilt/H23512.part0 build/verify/rebuilt/H23512.part1 build/verify/rebuilt/H23512.part2 build/verify/rebuilt/H23512.part3 > build/verify/rebuilt/H23512.packed
rm -f build/verify/rebuilt/H23512.part0 build/verify/rebuilt/H23512.part1 build/verify/rebuilt/H23512.part2 build/verify/rebuilt/H23512.part3
pin build/verify/rebuilt/H23512.packed 1413ba37919ce1855b313b62701c4a655279abd5439d4216845131982c0ef50c "rebuilt H23512.packed"

if [ "$mode" = full ]; then
    echo "== 7. Exact row Gram of the rebuilt matrices (slices cover every unordered pair once)"
    gram() {  # gram ORDER BOUNDARIES...: verify_big on consecutive row slices of the rebuilt matrix
        n=$1; shift
        total=0
        r0=$1; shift
        for r1 in "$@"; do
            run "H($n): Gram, rows [$r0, $r1)" $B/verify_big packed build/verify/rebuilt/H$n.packed $n $r0 $r1
            expect "rows [$r0, $r1) x earlier rows:"
            expect "each at distance $((n / 2))"
            total=$((total + $(sed -n 's/.*earlier rows: \([0-9]*\) pairs.*/\1/p' "$out/last.out")))
            r0=$r1
        done
        [ "$r0" = "$n" ] && [ "$total" = $((n * (n - 1) / 2)) ] || { echo "slices do not cover H($n)" >&2; exit 1; }
        echo "PASS order=$n pairs=$total distance=$((n / 2))"
        echo "MATCH exact row Gram of H($n): H H^T = $n I"
    }
    gram 20344 0 8305 11746 14385 16611 18571 20344
    gram 21496 0 8776 12411 15200 17551 19623 21496
    gram 23512 0 8887 12568 15392 17773 19871 21768 23512
fi

echo "== Summary"
awk -F '\t' '$1 != "NA" {s += $1; c++; if ($1 > m) {m = $1; l = $2}} END {printf "CPU total %.2f s over %d timed processes; largest %.2f s (%s)\n", s, c, m, l}' "$out/cpu.tsv"
echo "ALL CHECKS PASSED ($mode)"
