HAND_SIZE = 6


def matches(card, top):
    return card.port == top.port or card.number == top.number


def resolve(table, card, bridge):
    if card.number == 1 and bridge:
        table.steps = 0
    elif card.number == 2:
        table.reverse()
    elif card.number == 3:
        table.reverse()
        table.draw(next(table.rivals()), 6)
        table.steps = 2
    elif card.number == 4:
        table.steps = 2
    elif card.number == 5 and bridge:
        table.reverse()
        for seat in table.rivals():
            if len(table.hands[seat]) == 1:
                table.draw(seat, 2)
        table.steps = 2
    elif card.number == 6 and bridge:
        for seat in table.rivals():
            if len(table.hands[seat]) <= 2:
                table.draw(seat, 1)
