# Hangman over TCP (C, sockets, pthreads)

Homework for the *Computer Networks* course (PMF Zagreb, 2022/23).

A hangman game played over TCP. The server holds a hard-coded word (`GVARDIOL`), serves up to three
players at the same time (one thread per client) and allows 5 wrong guesses. The client sends one letter
per turn and shows the word with the unknown letters as `?`. When a game ends the server ranks it among
all games played so far (finished games first, then by guesses left, then by letters still hidden) and
sends the whole leaderboard to the client, which marks the player's own place with `*`.

| File | Contents |
|---|---|
| `vjesaloServer.c` | Server: accept loop, thread pool, game logic, leaderboard (linked list) |
| `vjesaloKlijent.c` | Client: reads letters, prints the word and the leaderboard |
| `vjesaloProtokol.c/.h` | Message framing (length + type + text) and message types |

## Building and running (Linux)

```sh
gcc -o vjesaloServer vjesaloServer.c vjesaloProtokol.c -pthread
gcc -o vjesaloKlijent vjesaloKlijent.c vjesaloProtokol.c
./vjesaloServer 54321
./vjesaloKlijent 127.0.0.1 54321      # in another terminal
```

## Credits

The protocol functions (`vjesaloProtokol.c`), the socket set-up and the thread-pool loop in the server
come from the templates and examples given in the course; the game, the protocol messages and the
leaderboard are my own.

Identifiers and comments are in Croatian (*vješalo* = hangman, *rang lista* = leaderboard).

## Known issues

- The client sends the guessed letter as `&slovo`, a single `char` without a terminating `'\0'`, but
  `posaljiPoruku()` uses `strlen()` on it.
- In `obradiZAPOCNI()` the string of `?` characters is not `'\0'`-terminated before it is printed with
  `%s`.
- The `sljedeci` pointers of the leaderboard list (the head node and each new result) are never set
  to `NULL`, so walking the list relies on `malloc` returning zeroed memory.
- The leaderboard and the game counter are shared between client threads without a mutex.
- Every guess is appended to the 32-character `pokusaji` buffer, even a repeated one, so guessing the
  same correct letter many times overflows it.
