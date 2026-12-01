import httpx2
from fastapi import APIRouter, HTTPException, Query

from app.auctions import fetch_auctions, latest_for
from app.schemas.tbill import MarketQuote, TbillQuote
from app.tbill import quote, settle

router = APIRouter(tags=["tbills"])


@router.get("/tbills/current", response_model=MarketQuote)
def current_quote(
    tenor: int = Query(gt=0, le=365),
    face: float = Query(gt=0),
) -> MarketQuote:
    try:
        rows = fetch_auctions()
    except httpx2.HTTPError as exc:
        raise HTTPException(status_code=502, detail="auction feed unavailable") from exc
    auction = latest_for(rows, tenor)
    if auction is None:
        raise HTTPException(status_code=404, detail="no auction for this tenor")
    priced = settle(tenor, auction["stop_rate"], face)
    return MarketQuote(auction_date=auction["auction_date"], **priced)


@router.get("/tbills", response_model=TbillQuote)
def tbill_quote(
    tenor: int = Query(gt=0, le=365),
    rate: float = Query(ge=0, lt=100),
) -> TbillQuote:
    return TbillQuote(**quote(tenor, rate))
