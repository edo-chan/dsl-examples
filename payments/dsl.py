from pathlib import Path

import yaml

AMOUNTS = {
    "order.picked_up": {"order.total"},
    "shipment.sent": {"order.total", "shipment.total"},
}


def parse(text):
    # Keep YAML pairs until we have checked for duplicate events.
    root = yaml.compose(text, Loader=yaml.SafeLoader)
    if not isinstance(root, yaml.MappingNode) or len(root.value) != 1:
        raise ValueError("expected one capture table")
    name, table = root.value[0]
    if name.value != "capture" or not isinstance(table, yaml.MappingNode):
        raise ValueError("expected capture table")

    amounts = {}
    for event, field in table.value:
        if not isinstance(event, yaml.ScalarNode) or event.value not in AMOUNTS:
            raise ValueError("unknown event")
        if event.value in amounts:
            raise ValueError(f"duplicate rule for {event.value}")
        if (
            not isinstance(field, yaml.ScalarNode)
            or field.value not in AMOUNTS[event.value]
        ):
            raise ValueError(f"invalid amount for {event.value}")
        amounts[event.value] = field.value
    return amounts


amounts = parse(Path(__file__).with_name("rules.yaml").read_text())


def capture(event, order_total):
    field = amounts.get(event.kind)
    if field == "order.total":
        return order_total
    if field == "shipment.total":
        return event.shipment_total
    return None
