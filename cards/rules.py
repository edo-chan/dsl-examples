def after(event):
    if event == "draw":
        return "gain_life"
    if event == "gain_life":
        return "draw"
    return None
