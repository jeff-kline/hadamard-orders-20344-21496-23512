SHELL := /bin/sh
CXX ?= c++
# Use CXXFLAGS=-O3 with a compiler that rejects -march=native; the outputs do not depend on it.
CXXFLAGS ?= -O3 -march=native
PY ?=
PDFLATEX ?= pdflatex
export SOURCE_DATE_EPOCH := 1796774400
export FORCE_SOURCE_DATE := 1
export TZ := UTC
export OMP_NUM_THREADS := 1
export OPENBLAS_NUM_THREADS := 1
export VECLIB_MAXIMUM_THREADS := 1
export MKL_NUM_THREADS := 1

PROGRAMS := build/theorem_stream build/verify_big build/build_sp2_general

.PHONY: verify verify-quick paper
verify: $(PROGRAMS)
	@test -n "$(PY)" || { echo "Set PY=/path/to/python3 (with NumPy), e.g. make verify PY=python3"; exit 2; }
	@PY="$(PY)" sh verify.sh full

verify-quick: $(PROGRAMS)
	@test -n "$(PY)" || { echo "Set PY=/path/to/python3 (with NumPy), e.g. make verify-quick PY=python3"; exit 2; }
	@PY="$(PY)" sh verify.sh quick

build:
	@mkdir -p build

build/theorem_stream: evidence/theorem_stream.cpp | build
	$(CXX) $(CXXFLAGS) -std=c++17 $< -o $@

build/verify_big: evidence/verify_big.cpp | build
	$(CXX) $(CXXFLAGS) -std=c++17 $< -o $@

build/build_sp2_general: evidence/build_sp2_general.cpp | build
	$(CXX) $(CXXFLAGS) -std=c++17 $< -o $@

paper:
	@mkdir -p build/tex
	@$(PDFLATEX) -halt-on-error -interaction=batchmode -output-directory=build/tex paper/main.tex
	@$(PDFLATEX) -halt-on-error -interaction=batchmode -output-directory=build/tex paper/main.tex
	@! grep -E 'Overfull|undefined references|undefined citations|Warning:' build/tex/main.log
	@cp build/tex/main.pdf paper/main.pdf
