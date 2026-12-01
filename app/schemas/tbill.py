from pydantic import BaseModel


class TbillQuote(BaseModel):
    tenor: int
    discount_rate: float
    true_yield: float
    price: float


class MarketQuote(TbillQuote):
    auction_date: str
    face: float
    consideration: float
    discount: float
