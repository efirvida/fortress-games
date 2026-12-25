"""The game of 1995 itself, compiled from its sources and played by pipes.

Free Pascal builds ``FORT1.PAS`` and ``FORT2.PAS`` with their rules, words and
texts as they were (``CASTLES``, ``LEXIC``, ``VOCABL``, ``EQSTRING``,
``STRCOLL``).  Only the machine is replaced, by the units in ``pascal/``:
screen, keyboard, sound, menu and command line.

To play it: ``python -m fortaleza.tests.original 1`` (or 2).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from fortaleza.tests.source import SOURCE

MACHINE = Path(__file__).with_name("pascal")
STORY = ("FORT1", "FORT2", "CASTLES", "LEXIC", "VOCABL", "EQSTRING", "STRCOLL")
ASKED = "\x1e"  # our keyboard writes it when the game waits for an order
QUESTION = "¿Qué desea hacer?"
FAREWELL = "¿Desea salvar su rastro (S/N)?"
# Part II hands over the history of the keyboard a line before there is one.
# DOS let it read whatever was in the address 0; here it would end the game.
HISTORY = b"PHistTTY(Tele)^.SetHistory( PHistColl(f^.track) );"

COMPILER = shutil.which("fpc")


def build(folder: Path) -> Path:
    """Compile both parts in *folder* and return it."""
    for unit in MACHINE.glob("*.pas"):
        shutil.copy(unit, folder)
    for name in STORY:
        code = (SOURCE / f"{name}.PAS").read_bytes()
        if name == "FORT2":
            assert code.count(HISTORY) == 1
            code = code.replace(HISTORY, b"")
        (folder / f"{name}.PAS").write_bytes(code)
    for part in (1, 2):
        done = subprocess.run(
            [COMPILER, "-Mtp", f"FORT{part}.PAS"], cwd=folder, capture_output=True
        )
        assert done.returncode == 0, done.stdout.decode("cp437")
    return folder


def play(folder: Path, part: int, commands: list[str]) -> list[str]:
    """Return what the game says on starting and after each of *commands*.

    It is shorter than them if the game ends before.
    """
    done = subprocess.run(
        [folder / f"FORT{part}"], cwd=folder, capture_output=True, timeout=30,
        input="".join(f"{command}\n" for command in commands).encode("cp437"),
    )
    assert done.returncode == 0, done.stdout.decode("cp437")[-500:]
    answers = done.stdout.decode("cp437").split(ASKED)
    if len(answers) > len(commands):
        answers = answers[:len(commands) + 1]  # it waits for one more
    return [
        plain(answer).removesuffix(QUESTION).removesuffix(FAREWELL).strip()
        for answer in answers
    ]


def plain(text: str) -> str:
    """Return *text* without the breaks of its lines, which each screen puts."""
    return " ".join(text.split())


def main() -> None:
    """Play the part that the command line says, the first if none."""
    part = sys.argv[1] if len(sys.argv) > 1 else "1"
    if part not in ("1", "2"):
        sys.exit("Diga 1 o 2, la parte que quiere jugar.")
    if COMPILER is None:
        sys.exit("Hace falta Free Pascal: dnf install fpc, o apt install fpc.")
    with tempfile.TemporaryDirectory() as folder:
        build(Path(folder))
        game = subprocess.Popen(
            [Path(folder) / f"FORT{part}"], cwd=folder,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        )
        width = shutil.get_terminal_size().columns - 1
        for line in game.stdout:
            text = line.decode("cp437").rstrip("\r\n")
            if text != ASKED:
                print("\n".join(textwrap.wrap(text, width)))
                continue
            try:
                order = input("► ")
            except (EOFError, KeyboardInterrupt):
                break
            game.stdin.write(order.encode("cp437", "replace") + b"\n")
            game.stdin.flush()
        game.stdin.close()
        game.stdout.close()
        game.wait()


if __name__ == "__main__":
    main()
