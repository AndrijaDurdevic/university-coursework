# Financer – a small programming language for currency calculations (Python)

Second homework for the *Interpretation of Programs* course (PMF Zagreb, 2022/23), written in a team of
two. <!-- TODO: teammate's name -->

The assignment was to design a small programming language and implement it in Python with `vepar`, the
lexer/parser framework used in the course. Our language, *Financer*, has C++-like syntax and built-in
types for working with money over time:

- `kapital` – an amount with a currency, e.g. `5EUR`;
- `vrijeme` – a point in time (hour / day / month / year), with arithmetic such as `t += 5DANA`;
- `tecaj` – an exchange rate given as a series of values over time, which can be read from a file;
- `kupovna_moc` – the purchasing power of some capital at a given time under a given exchange rate.

Besides these there are `int`, `double`, `string`, maps (`polje`), `if`, `for`, functions, printing and
file reading/writing. `readme.txt` (in Croatian) describes the idea; `primjer_programa.txt` and
`primjer_programa[2].txt` contain example programs.

| File | Contents |
|---|---|
| `financer.py` | Lexer, recursive-descent parser and abstract syntax tree classes (about 35 node types) |
| `financer_bez_AST(za_pokretanje).py` | A version without the syntax-tree evaluation, used to run the parser on the example programs |

## Running

Both files import `vepar` (`from vepar import *`), the course's parsing framework, which is not part of
this repository; put `vepar.py` from the course repository next to them. Then

```sh
python "financer_bez_AST(za_pokretanje).py"
```

lexes and parses the example programs and prints their syntax trees, and then starts an interactive
prompt.

## Known issues

- Execution is unfinished: programs are parsed, but evaluating them stops at the first variable lookup
  (`nedeklarirano IME`). The original `readme.txt` says as much (*"nismo još stigli uredit da proradi"*).

Identifiers, comments and messages are in Croatian.
