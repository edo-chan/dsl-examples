def discount(code, subtotal):
    if code is None:
        return 0
    if code == "LOOK20" and subtotal >= 10000:
        return subtotal * 20 // 100
    raise ValueError("coupon unavailable")


def shipping(service, goods):
    if service == "standard":
        return (0 if goods >= 6000 else 600), 5
    if service == "express":
        return 1200, 2
    raise ValueError("unknown service")


def return_days(category):
    return {"clothing": 30, "accessories": 14, "final_sale": 0}[category]


def late_credit(service, goods, days_late):
    if service == "express" and goods >= 10000 and days_late >= 2:
        return 2000
    if service == "express" and goods >= 5000 and days_late >= 1:
        return 1200
    if service == "standard" and goods >= 7500:
        if days_late >= 7:
            return 1000
        if days_late >= 3:
            return 500
    return 0
