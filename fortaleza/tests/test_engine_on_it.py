"""What the engine promises, on a game as long as this one."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from fortress_engine.autoplay import GraphAudit
from fortress_engine.engine.session import build_session
from fortress_engine.entities.loader import EntityLoader
from fortress_engine.persistence import SQLiteWorldStateRepository
from fortress_engine.plugins.template_narrator import (
    _NO_ACTION_REASONS,
    TemplateNarrator,
)

WORLD = Path(__file__).resolve().parents[1]

PLAY = """
import json, sys
from pathlib import Path
from fortress_engine.engine.session import build_session
world, script = map(Path, sys.argv[1:])
session = build_session(world)
session.event_bus.subscribe("*", lambda e: print(
    e.type, e.turn_number, json.dumps(e.payload, default=repr)))
for line in script.read_text(encoding="utf-8").splitlines():
    if line and not line.startswith("#"):
        session.orchestrator.execute_turn(line)
print(json.dumps(session.state.to_dict()))
"""


def commands(part):
    text = (WORLD / f"walkthrough-{part}.txt").read_text(encoding="utf-8")
    return [line for line in text.splitlines() if line and not line.startswith("#")]


class Game:
    def __init__(self, db):
        self.texts = []
        self.session = build_session(
            WORLD, output=self.texts.append, repository=SQLiteWorldStateRepository(db)
        )
        self.state = self.session.state
        self.events = []
        self.session.event_bus.subscribe("*", self.events.append)

    def say(self, *said):
        for command in said:
            self.texts.clear()
            self.session.orchestrator.execute_turn(command)
        return "\n".join(self.texts)

    def replay(self):
        saves = self.session.orchestrator._save_system
        state, _ = saves.replay(saves._unsaved)
        state.turn_number = self.state.turn_number
        return state.to_dict()


def test_the_same_commands_give_the_same_events():
    """Python orders sets differently in each run; the game must not."""
    runs = [
        subprocess.run(
            [sys.executable, "-c", PLAY, WORLD, WORLD / "walkthrough-1.txt"],
            env={**os.environ, "PYTHONHASHSEED": seed, "PYTHONIOENCODING": "utf-8"},
            capture_output=True, encoding="utf-8", check=True,
        ).stdout.splitlines()
        for seed in ("1", "2")
    ]
    assert len(runs[0]) > 50
    assert runs[0] == runs[1]


def test_the_log_rebuilds_the_whole_game(tmp_path):
    game = Game(tmp_path / "games.db")
    for number, command in enumerate(commands(1) + commands(2), 1):
        game.say(command)
        if number % 40 == 0:
            assert game.replay() == game.state.to_dict()
    assert game.events[-2].type == "game_completed"
    assert game.replay() == game.state.to_dict()


def test_a_save_from_part_two_brings_its_map_and_its_goal(tmp_path):
    first = Game(tmp_path / "games.db")
    script = commands(2)
    first.say(*commands(1), *script[:30], "salvar 3")
    later = Game(tmp_path / "games.db")
    assert later.state.current_episode_id == "episode-01"
    assert later.say("cargar 3") == "Partida cargada de la ranura 3."
    assert later.state.current_episode_id == "episode-02"
    assert later.state.to_dict() == first.state.to_dict()
    later.say(*script[30:])
    kinds = {event.type for event in later.events}
    assert "error_output" not in kinds and "game_completed" in kinds


def test_it_never_says_more_than_the_original():
    loader = EntityLoader(str(WORLD))
    messages = TemplateNarrator(messages=loader.load_vocabulary().messages)._messages
    said = {
        messages[f"error_output.{code}"]
        for code in ("no_action", *_NO_ACTION_REASONS) if code != "empty"
    }
    assert said == {"No le comprendo."}
    assert messages["error_output.empty"] == ""
    config = loader.load_world_config()
    assert (config["undo_levels"], config["text_fidelity"]) == (0, "strict")


@pytest.mark.parametrize("episode_id", ["episode-01", "episode-02"])
def test_the_audit_of_its_map_finds_no_error(episode_id):
    loader = EntityLoader(str(WORLD))
    episode = next(e for e in loader.load_episodes() if e.id == episode_id)
    report = GraphAudit(loader, episode).run()
    assert episode.start_anchor in report.reachable_rooms
    assert json.dumps(report.to_dict())
    assert [f.category for f in report.findings if f.severity == "ERROR"] == []
