# Financer – a small programming language for currency calculations (Python)

Second homework for the *Interpretation of Programs* course (PMF Zagreb, 2022/23), written in a team of
two. <!-- TODO: teammate's name --> I wrote the lexer, the grammar and the parser (parts 1–3 below).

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

## Structure

`financer.py` is made of five parts, in this order:

| Part | Lines | Contents |
|---|---|---|
| 1. Tokens and lexer | 1–72 | Token types (`class T`) – keywords, operators, amounts with a currency such as `5EUR`, dates – and the lexer `valute_lex()` |
| 2. Grammar | 73–99 | The context-free grammar of the language, written out as comments |
| 3. Parser | 100–466 | Recursive-descent parser (`class P`) that follows the grammar and builds the syntax tree |
| 4. Syntax tree and evaluation | 467–1072 | About 35 node classes: the money, exchange-rate and time types, date arithmetic, expressions, `if` / `for`, functions, printing and file I/O |
| 5. Example programs and driver | 1073–1287 | Financer programs used for testing, the code that parses and runs them, and an interactive prompt |

`financer_bez_AST(za_pokretanje).py` contains parts 1–3 and a driver without the evaluation; it is the
version used to run the parser on the example programs.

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
