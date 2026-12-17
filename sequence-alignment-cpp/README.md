# Sequence alignment (C++)

Seminar for the *Design and Analysis of Algorithms* course (PMF Zagreb, 2022/23).

Global alignment of two strings with a cost for every gap and for every mismatched pair:

- `optimalno_poravnanje()` – the Needleman–Wunsch dynamic-programming algorithm with traceback,
  O(m·n) time and space;
- `razdjeljavanje_problema()` / `pronadi_koordinatu()` – a divide-and-conquer version (Hirschberg's idea)
  that only keeps two rows of the table to find where the optimal path crosses the middle row, then
  recurses on both halves; O(m·n) time and linear extra space for the table.

`main()` aligns the two strings defined at the top of the file (`prvaRijec`, `drugaRijec`, with gap cost 2
and mismatch cost 3) using the divide-and-conquer version and prints the cost and the alignment.

The presentation (`poravnavanjeNizova.pptx`, `poravnavanjeNizovaFinal.pdf`, in Croatian) explains the
problem, proves the recurrence, walks through an example table and analyses the complexity of both
versions. Its last slide lists the sources used.

## Building and running

```sh
g++ -std=c++17 -o poravnavanje poravnavanje_nizova.cpp
./poravnavanje
```

The tables are variable-length arrays (`int tablica[m+1][n+1]`), a GCC/Clang extension, so the code
builds with g++ or clang++ but not with MSVC.

Identifiers and comments are in Croatian (*poravnanje* = alignment, *praznina* = gap).

## Known issues

- In `pronadi_koordinatu()` the last column of each backward row is set to
  `cijenaNedostajeceg*(drugiPodstring.length() - i)`; it should use the length of the *first* string.
  With strings of different lengths the split point can be wrong, and the divide-and-conquer version
  then returns a valid but non-optimal alignment (about 4% of random DNA string pairs of length up to
  11 in a test against the full table). `optimalno_poravnanje()` is not affected.
