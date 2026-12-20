from pathlib import Path

import yaml


class RuleLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        values = super().construct_mapping(node, deep)
        if len(values) != len(node.value):
            raise ValueError("duplicate key")
        return values


def parse(text):
    rules = yaml.load(text, Loader=RuleLoader)
    if not isinstance(rules, dict) or rules.keys() != {
        "hand_size",
        "match_any",
        "plays",
    }:
        raise ValueError("expected hand_size, match_any and plays")
    size = rules["hand_size"]
    if type(size) is not int or not 1 <= size <= 11:
        raise ValueError("invalid hand size")
    fields = rules["match_any"]
    if (
        not isinstance(fields, list)
        or not fields
        or any(k not in ("number", "port") for k in fields)
    ):
        raise ValueError("invalid matching fields")
    if not isinstance(rules["plays"], list):
        raise TypeError("expected a list of plays")
    seen = set()
    for play in rules["plays"]:
        if not isinstance(play, dict) or play.keys() != {"when", "then"}:
            raise ValueError("expected when and then")
        when, actions = play["when"], play["then"]
        if not isinstance(when, dict) or when.keys() - {"number", "bridge"}:
            raise ValueError("invalid condition")
        number = when.get("number")
        if type(number) is not int or not 1 <= number <= 6:
            raise ValueError("invalid number")
        if number in seen:
            raise ValueError("duplicate number")
        seen.add(number)
        if "bridge" in when and type(when["bridge"]) is not bool:
            raise ValueError("invalid bridge condition")
        if not isinstance(actions, list) or not actions:
            raise ValueError("expected actions")
        for action in actions:
            if action in ("again", "skip", "reverse"):
                continue
            if not isinstance(action, dict) or action.keys() - {
                "draw",
                "target",
                "at_most",
            }:
                raise ValueError("unknown action")
            if action.get("target") not in ("next", "rivals"):
                raise ValueError("invalid target")
            if type(action.get("draw")) is not int or not 1 <= action["draw"] <= 48:
                raise ValueError("invalid draw")
            if "at_most" in action and (
                type(action["at_most"]) is not int or action["at_most"] < 1
            ):
                raise ValueError("invalid hand limit")
    return rules


RULES_FILE = Path(__file__).parent.parent / "feature" / "rules.yaml"
rules = parse(RULES_FILE.read_text())
HAND_SIZE = rules["hand_size"]


def matches(card, top):
    return any(getattr(card, key) == getattr(top, key) for key in rules["match_any"])


def resolve(table, card, bridge):
    for play in rules["plays"]:
        when = play["when"]
        if card.number != when["number"] or bridge != when.get("bridge", bridge):
            continue
        for action in play["then"]:
            if action == "again":
                table.steps = 0
            elif action == "skip":
                table.steps = 2
            elif action == "reverse":
                table.reverse()
            else:
                for seat in table.rivals():
                    if (
                        "at_most" not in action
                        or len(table.hands[seat]) <= action["at_most"]
                    ):
                        table.draw(seat, action["draw"])
                    if action["target"] == "next":
                        break
