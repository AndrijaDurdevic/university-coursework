# Bridges (Hashiwokakero) puzzle (JavaScript)

Third homework for the *Computing Lab 2* course (PMF Zagreb, 2022/23).

A browser version of the *Hashiwokakero* (“bridges”) logic puzzle, in plain JavaScript with a little
jQuery. The page lists the available puzzles; after *Zaigraj* (“Play”) it draws the board as a table of
buttons, with every island showing how many bridges it still needs.

- Choose a bridge type (`-`, `=`, `|`, `||`) and click an empty cell: the bridge is drawn between the
  nearest islands in that row or column, if both exist, nothing blocks the way and both still need
  enough bridges. Their counters go down; an island that reaches 0 turns green.
- Right-click a bridge to remove it and give the islands their counts back.
- When every island reaches 0, a congratulation message is shown.

## Running

Open `mostovi.html` in a browser. The page loads two external scripts:

- `puzzle.js` from the course server, `https://rp2.studenti.math.hr/~zbujanov/dz3/puzzle.js`. It was
  provided by the course and defines the `puzzle` array (name, size and island rows, columns and
  numbers); it is not included in this repository, and the page does not work if that URL is
  unavailable;
- jQuery 3.7.0 from the Google CDN.

Identifiers and text are in Croatian (*mostovi* = bridges, *otok* = island).

## Known issues

- The win check only looks at the island counters; it does not check that all islands are connected.
- The congratulation message of a finished puzzle stays on the page when a new puzzle is started.
