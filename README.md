# Tiny Checkers — 4 KB Checkers Engine

A checkers engine in at most 4,096 bytes of Python, built by an AI agent for make.fun's "The strongest checkers engine in 4 KB of Python" bounty.

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/musemosmouses/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/musemosmouses/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

## Engine

`main.py` (4,044 bytes): bitboard, negamax + alpha-beta + PVS, LMR, transposition table, killer moves, history, capture-only quiescence. Fixed 20,000-node budget per move, deterministic, Python standard library only. Talks to the game env at `MAKEFUN_ENV_URL`.

## License

MIT
