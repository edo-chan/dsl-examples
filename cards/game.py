def play(after, deck_size, first="draw"):
    """Record successful actions. Drawing from an empty deck ends the chain."""
    if type(deck_size) is not int or deck_size < 0:
        raise ValueError("invalid deck size")
    history = []
    action = first
    while action is not None:
        if action in ("draw", "put"):
            if not deck_size:
                break
            deck_size -= 1
        elif action == "gain_life":
            if history and history[-1] == "gain_life":
                raise ValueError("life gain triggers itself indefinitely")
        else:
            raise ValueError("unknown card action")
        history.append(action)
        action = after(action)
    return history
