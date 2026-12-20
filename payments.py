def capture(event, order_total):
    if event.kind == "order.picked_up":
        return order_total
    if event.kind == "shipment.sent":
        return event.shipment_total
    return None
