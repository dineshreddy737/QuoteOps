"""Compare fixed-quantity supplier quotes using exact decimal arithmetic."""
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def number(value, name, *, positive=False):
    if value is None or isinstance(value, bool):
        raise ValueError(f"{name} is missing or invalid")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{name} is invalid") from None
    if not result.is_finite() or result < 0 or (positive and result == 0):
        raise ValueError(f"{name} must be {'positive' if positive else 'non-negative'} and finite")
    return result


def compare_quotes(request, quotes):
    """Return a ranking of comparable quotes and explicit review reasons.

    V1 compares only quotes for exactly the requested quantity. Bag quantities
    must be whole; prices are per kg or per whole bag. Shipping is mandatory.
    """
    quantity = number(request.get("quantity_kg"), "requested quantity", positive=True)
    deadline = number(request.get("deadline_days"), "deadline", positive=True)
    product = request.get("product")
    if not isinstance(product, str) or not product.strip():
        raise ValueError("request product is required")
    if request.get("currency") != "INR" or request.get("tax_treatment") != "inclusive":
        raise ValueError("v1 requires INR and tax-inclusive prices")
    results = []
    for quote in quotes:
        supplier = quote.get("supplier") or "Unknown supplier"
        try:
            if not isinstance(quote.get("supplier"), str) or not quote["supplier"].strip():
                raise ValueError("supplier is missing")
            if not isinstance(quote.get("product"), str) or quote["product"].strip().casefold() != product.strip().casefold():
                raise ValueError("product is missing or incompatible")
            if quote.get("currency") != "INR" or quote.get("tax_treatment") != "inclusive":
                raise ValueError("currency or tax treatment is missing or incompatible")
            amount = number(quote.get("quantity"), "quantity", positive=True)
            unit = quote.get("unit")
            price_unit = quote.get("price_unit")
            if unit not in ("kg", "bag") or price_unit not in ("kg", "bag"):
                raise ValueError("unsupported quantity or price unit")
            bag_weight = None
            if unit == "bag" or price_unit == "bag":
                bag_weight = number(quote.get("bag_weight_kg"), "bag weight", positive=True)
            if unit == "bag" and amount != amount.to_integral_value():
                raise ValueError("bag quantity must be a whole number")
            kg = amount if unit == "kg" else amount * bag_weight
            if kg != quantity:
                raise ValueError("quoted quantity does not match the purchase request")
            price = number(quote.get("price"), "price", positive=True)
            shipping = number(quote.get("shipping"), "shipping")
            delivery = number(quote.get("delivery_days"), "delivery time")
            if delivery != delivery.to_integral_value():
                raise ValueError("delivery time must be a whole number of days")
            if delivery > deadline:
                raise ValueError("delivery is later than the deadline")
            if price_unit == "bag":
                bags = kg / bag_weight
                if bags != bags.to_integral_value():
                    raise ValueError("requested quantity is not a whole number of bags")
                goods = bags * price
            else:
                goods = kg * price
            total = goods + shipping
            results.append({"supplier": supplier, "status": "comparable", "quantity_kg": kg,
                            "goods_cost": goods, "shipping": shipping, "total": total})
        except (ValueError, InvalidOperation) as exc:
            results.append({"supplier": supplier, "status": "needs_review", "reason": str(exc)})
    ranked = sorted((r for r in results if r["status"] == "comparable"), key=lambda r: r["total"])
    # Ties are reported together; an incomplete offer is never ranked.
    winners = [r["supplier"] for r in ranked if r["total"] == ranked[0]["total"]] if ranked else []
    return {"results": results, "ranking": ranked, "recommended_suppliers": winners,
            "review_required": any(r["status"] == "needs_review" for r in results)}


def main():
    data = json.loads((Path(__file__).parent / "data" / "sample_quotes.json").read_text(encoding="utf-8"), parse_float=Decimal)
    result = compare_quotes(data["request"], data["quotes"])
    print(json.dumps(result, indent=2, default=str))
    print("Recommendation is provisional; the buyer must review and decide.")


if __name__ == "__main__":
    main()
