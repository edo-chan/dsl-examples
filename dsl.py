"""A rule table maps each event to a single action or amount."""

from pathlib import Path

import yaml


def parse(text, verb, choices):
    # Keep pairs until we have checked for duplicate keys.
    root = yaml.compose(text, Loader=yaml.SafeLoader)
    if not isinstance(root, yaml.MappingNode) or len(root.value) != 1:
        raise ValueError(f"expected one {verb} table")
    name, table = root.value[0]
    if name.value != verb or not isinstance(table, yaml.MappingNode):
        raise ValueError(f"expected {verb} table")

    rules = {}
    for event, value in table.value:
        if not isinstance(event, yaml.ScalarNode) or event.value not in choices:
            raise ValueError("unknown event")
        if event.value in rules:
            raise ValueError(f"duplicate rule for {event.value}")
        if (
            not isinstance(value, yaml.ScalarNode)
            or value.value not in choices[event.value]
        ):
            raise ValueError(f"invalid {verb} rule for {event.value}")
        rules[event.value] = value.value
    return rules


here = Path(__file__).parent
after = parse(
    (here / "cards.yaml").read_text(),
    "after",
    {event: {"draw", "gain_life"} for event in ("draw", "put", "gain_life")},
).get
amounts = parse(
    (here / "payments.yaml").read_text(),
    "capture",
    {
        "order.picked_up": {"order.total"},
        "shipment.sent": {"order.total", "shipment.total"},
    },
)


def capture(event, order_total):
    field = amounts.get(event.kind)
    if field == "order.total":
        return order_total
    if field == "shipment.total":
        return event.shipment_total
    return None
