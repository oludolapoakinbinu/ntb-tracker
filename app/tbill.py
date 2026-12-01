def quote(tenor: int, rate: float) -> dict[str, float | int]:
    discount = rate / 100
    accrual = discount * tenor / 365
    price = 100 * (1 - accrual)
    true_yield = discount / (1 - accrual) * 100
    return {
        "tenor": tenor,
        "discount_rate": round(rate, 4),
        "true_yield": round(true_yield, 4),
        "price": round(price, 4),
    }


def settle(tenor: int, rate: float, face: float) -> dict[str, float | int]:
    priced = quote(tenor, rate)
    consideration = round(float(face) * float(priced["price"]) / 100, 2)
    return {
        **priced,
        "face": round(face, 2),
        "consideration": consideration,
        "discount": round(face - consideration, 2),
    }
