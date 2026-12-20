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
        "coupons",
        "shipping",
        "return_days",
        "late_credits",
    }:
        raise ValueError("invalid policy sections")
    for key in ("coupons", "shipping", "return_days"):
        table = rules[key]
        if not isinstance(table, dict) or any(
            type(k) is not str or not k for k in table
        ):
            raise ValueError(f"invalid {key} table")
    for coupon in rules["coupons"].values():
        if not isinstance(coupon, dict) or coupon.keys() - {"category"} != {
            "minimum",
            "percent",
        }:
            raise ValueError("invalid coupon")
        if "category" in coupon and (
            not isinstance(coupon["category"], str)
            or coupon["category"] not in rules["return_days"]
        ):
            raise ValueError("invalid coupon category")
        if type(coupon["minimum"]) is not int or coupon["minimum"] < 0:
            raise ValueError("invalid minimum")
        if type(coupon["percent"]) is not int or not 1 <= coupon["percent"] <= 100:
            raise ValueError("invalid percent")
    for service in rules["shipping"].values():
        if not isinstance(service, dict) or service.keys() not in (
            {"fee", "days"},
            {"fee", "days", "free_at"},
        ):
            raise ValueError("invalid shipping fields")
        if any(type(n) is not int or n < 0 for n in service.values()):
            raise ValueError("invalid shipping amount or days")
    if any(type(n) is not int or n < 0 for n in rules["return_days"].values()):
        raise ValueError("invalid return window")
    if not isinstance(rules["late_credits"], list):
        raise TypeError("expected a list of credits")
    for credit in rules["late_credits"]:
        if not isinstance(credit, dict) or credit.keys() != {
            "service",
            "min_goods",
            "days_late",
            "wallet",
        }:
            raise ValueError("invalid credit fields")
        if (
            type(credit["service"]) is not str
            or credit["service"] not in rules["shipping"]
        ):
            raise ValueError("unknown service")
        if any(
            type(credit[k]) is not int or credit[k] < 0
            for k in ("min_goods", "days_late", "wallet")
        ):
            raise ValueError("invalid credit amounts")
        if credit["days_late"] == 0 or credit["wallet"] == 0:
            raise ValueError("expected positive delay and credit")
    return rules


RULES_FILE = Path(__file__).parent.parent / "feature" / "rules.yaml"
rules = parse(RULES_FILE.read_text())


def coupon_terms(code, subtotal):
    if code is None:
        return 0, None
    coupon = rules["coupons"].get(code)
    if not coupon or subtotal < coupon["minimum"]:
        raise ValueError("coupon unavailable")
    return coupon["percent"], coupon.get("category")


def shipping(service, goods):
    option = rules["shipping"].get(service)
    if not option:
        raise ValueError("unknown service")
    free = "free_at" in option and goods >= option["free_at"]
    return (0 if free else option["fee"]), option["days"]


def return_days(category):
    return rules["return_days"][category]


def late_credit(service, goods, days_late):
    for rule in rules["late_credits"]:
        if (
            service == rule["service"]
            and goods >= rule["min_goods"]
            and days_late >= rule["days_late"]
        ):
            return rule["wallet"]
    return 0
