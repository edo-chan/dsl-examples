from pathlib import Path

import yaml


def parse(text):
    # Keep YAML pairs until we have checked for duplicate triggers.
    root = yaml.compose(text, Loader=yaml.SafeLoader)
    if not isinstance(root, yaml.MappingNode) or len(root.value) != 1:
        raise ValueError("expected one after table")
    name, table = root.value[0]
    if name.value != "after" or not isinstance(table, yaml.MappingNode):
        raise ValueError("expected after table")

    triggers = {}
    for event, action in table.value:
        if event.value not in ("draw", "put", "gain_life"):
            raise ValueError("unknown event")
        if event.value in triggers:
            raise ValueError(f"duplicate rule for {event.value}")
        if action.value not in ("draw", "gain_life"):
            raise ValueError(f"invalid after rule for {event.value}")
        triggers[event.value] = action.value
    return triggers


after = parse(Path(__file__).with_name("rules.yaml").read_text()).get
