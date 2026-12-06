# Linux (cluster): g++ con OpenMP incluso.
CXX = g++
CXXFLAGS = -O2 -std=c++17 -Wall -Wextra
OPENMP = -fopenmp

# macOS: il clang di Apple non include OpenMP, serve libomp di Homebrew.
ifeq ($(shell uname -s),Darwin)
CXX = clang++
LIBOMP := $(shell brew --prefix libomp)
OPENMP = -Xpreprocessor -fopenmp -I$(LIBOMP)/include
LDLIBS = -L$(LIBOMP)/lib -lomp -Wl,-rpath,$(LIBOMP)/lib
endif

triangoli: triangoli.cpp
	$(CXX) $(CXXFLAGS) $(OPENMP) $< -o $@ $(LDLIBS)

.PHONY: test clean
test: triangoli
	sh verifica.sh

clean:
	rm -f triangoli
