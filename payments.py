def capture(event, order_total):
    if event.kind == "order.picked_up":
        return order_total
    return None
