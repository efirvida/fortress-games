"""The pictures of the interface match the places and creatures of the world."""

from pathlib import Path

import yaml
from fortress_engine.events.event_types import EngineEvent
from fortress_tui.skin import load_skin
from fortress_tui.sound import cues_for

WORLD = Path(__file__).resolve().parents[1]
PICTURES = yaml.safe_load((WORLD / "tui" / "skin.yaml").read_text(encoding="utf-8"))["pictures"]


def ids(folder):
    return {path.stem for path in (WORLD / "episode-01" / folder).glob("*.yaml")}


def test_every_place_of_the_first_part_has_a_picture():
    assert PICTURES.keys() == {"episode-01"}
    assert PICTURES["episode-01"].keys() == ids("rooms")


def test_every_picture_is_there_and_used():
    used = set()
    for pictures in PICTURES["episode-01"].values():
        for one in [{"file": pictures}] if isinstance(pictures, str) else pictures:
            used.add(WORLD / "tui" / one["file"])
            assert one.get("seen") in {None, *ids("npcs")}
    assert used == set((WORLD / "tui" / "pictures").iterdir())


def event(kind, **payload):
    return EngineEvent.create(kind, 1, payload)


def test_it_sounds_when_the_original_did():
    skin = load_skin("fortaleza", None, WORLD)
    closed = {"crossing": True, "gate_code": "text_closed"}
    assert cues_for(skin, [
        event("error_output", error_code="blocked", data=closed),
        event("error_output", error_code="blocked", data={**closed, "crossing": False}),
        event("error_output", error_code="empty"),
        event("episode_completed"),
        event("game_over", reason="player_quit"),
        event("game_over", reason="player_death"),
    ]) == ["golpe", "victoria", "derrota"]
