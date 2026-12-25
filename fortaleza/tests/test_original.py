"""Our Fortaleza against the program of 1995, compiled, order by order.

Besides the walkthrough, it wanders: from any point of it, things are broken,
killed, given, taken and crossed without sense, up to death.  Left out is only
what ends the original itself: more than ten words overflow the table of
``EQSTRING.PAS``, and a quotation mark that is not closed hangs ``LEXIC.PAS``.
"""

import random

import pytest

from fortaleza.tests import original
from fortaleza.tests.game import Original
from fortaleza.tests.test_side_by_side import (
    Ours, any_command, both, walkthrough,  # noqa: F401
)

pytestmark = pytest.mark.skipif(
    original.COMPILER is None, reason="Free Pascal (fpc) is not installed"
)

WALKS = 30  # random walks per part
STEPS = 60
VERBS = (
    "atravesar ir tomar coger soltar dejar abrir matar asesinar observar mirar "
    "leer ver romper forzar preguntar interrogar inventario regalar dar "
    "destrozar cruzar porciento pesar miar orinar cls pasar"
).split()
LINKS = "con a por la el al diciendo respondiendo todo en de los un y".split()
MOST_WORDS = 10


@pytest.fixture(scope="module")
def program(tmp_path_factory):
    return original.build(tmp_path_factory.mktemp("pascal"))


def any_words(rng: random.Random, game: Original) -> str:
    """Return words of the game in any order, with the slips of who types."""
    names = [thing.name for thing in (*game.things * 3, *game.bag * 3)]
    for room in rng.sample(list(game.rooms.values()), 4):
        names += [thing.name for thing in room.things]
    words = [rng.choice(VERBS)] if rng.random() < 0.9 else []
    if rng.random() < 0.08:
        words.insert(0, rng.choice(("la", "el", "por", "al", "a", "con")))
    for _ in range(rng.randint(0, 5)):
        if rng.random() < 0.45 or not names:
            words.append(rng.choice(LINKS))
        else:
            words += rng.choice(names).split()[:rng.randint(1, 4)]
    said = " ".join(words[:MOST_WORDS])
    slip = rng.randrange(12)
    if slip == 0:
        said = f"  {said.replace(' ', '  ')} "
    elif slip == 1:  # the keyboard of then had few capitals with accent
        said = "".join(c.upper() if c.isascii() else c for c in said)
    elif slip == 2:
        said += rng.choice(".,!?;")
    elif slip == 3:
        said += "x" * rng.randint(15, 40)
    elif slip == 4 and said:
        at = rng.randrange(len(said))
        said = said[:at] + said[at + 1:]
    elif slip == 5:
        said = rng.choice(("", "   ", "123", "con", "a", "la", "terminar"))
    return said


def compare(program, part, ours, commands) -> None:
    said = [original.plain(ours.play(command)) for command in commands]
    assert list(zip(commands, said)) == list(
        zip(commands, original.play(program, part, commands)[1:], strict=True)
    )


def test_the_walkthrough_wins_the_original(program, both):  # noqa: F811
    part, ours = both
    commands = [
        said for command in walkthrough(part)
        for said in ("mirar", "inventario", "porciento", command)
    ]
    compare(program, part, ours.restart(), commands)
    assert original.play(program, part, [*commands, "mirar"])[-1].endswith("M. Cepero")


@pytest.mark.parametrize("seed", range(WALKS))
def test_wandering_says_the_same_as_the_original(program, both, seed):  # noqa: F811
    part, ours = both
    rng = random.Random(seed)
    guide = Original(part)  # only to choose words that make some sense
    way = walkthrough(part)
    commands = way[:rng.randrange(len(way))]
    for command in commands:
        guide.play(command)
    choose = any_words if seed % 2 else any_command
    for _ in range(STEPS):
        if guide.over:
            break
        commands.append(choose(rng, guide))
        guide.play(commands[-1])
    compare(program, part, ours.restart(), commands)
