# Fortress Games

Games for [fortress-engine](https://github.com/efirvida/fortress-engine), played in
[fortress-tui](https://github.com/efirvida/fortress-tui). Each game is a folder with
everything that belongs to it, its licence included.

| Game | Language | Original | Licence |
|---|---|---|---|
| [`fortaleza`](fortaleza) — La Fortaleza I and II | Spanish | Miguel Enrique Cepero, Merchise, 1995 | [GPLv3 or later](fortaleza/LICENSE) |
| [`zork`](zork) — Zork I, II and III | English | Marc Blank and Dave Lebling, Infocom, 1980–1982 | [MIT](zork/LICENSE); `scripts/` and `tests/`, [GPLv3](LICENSE) |

They are unofficial ports. The story, the texts and the puzzles are those of the
originals, and all rights remain with their authors and owners. `credits` in each
`world.yaml` says so before the game starts, with the differences from the original.

## Play

With [uv](https://docs.astral.sh/uv/) installed, nothing else is needed. This
downloads a game and starts it; the next time it is already there:

```bash
uvx --from git+https://github.com/efirvida/fortress-tui fortress-tui fortaleza
```

From a copy of this repository:

```bash
uv run fortress-tui fortaleza
```

## A game's folder

```
fortaleza/
├── world.yaml, episodes/, episode-01/, shared/   the world
├── tui/skin.yaml, tui/pictures/                  how fortress-tui shows it
├── tests/                                        the original as referee
├── docs/                                         analysis and original sources
└── LICENSE
```

`uv run pytest -n auto` runs every test; `uv run pytest fortaleza/tests`, those of a game.
Those of La Fortaleza compile the program of 1995 to compare with it, if `fpc` (Free Pascal) is installed.
To play that program, without its screen nor sound: `uv run python -m fortaleza.tests.original 1` (or `2`).
What follows a game's name is its own: engine and interface know nothing of it.

To paint the pictures of La Fortaleza again:

```bash
uv run --group art python fortaleza/tui/art/fortaleza.py fortaleza/tui/pictures
```
