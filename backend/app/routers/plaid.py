import logging

from fastapi import APIRouter, HTTPException

from app.models.plaid import (
    AccountResponse,
    ExchangeTokenRequest,
    ExchangeTokenResponse,
    LinkTokenResponse,
    SyncResult,
)
from app.services import plaid_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/plaid", tags=["plaid"])


@router.post("/create-link-token", response_model=LinkTokenResponse)
async def create_link_token():
    try:
        result = await plaid_service.create_link_token()
        return result
    except Exception as e:
        logger.error("Failed to create link token", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/exchange-token", response_model=ExchangeTokenResponse)
async def exchange_token(body: ExchangeTokenRequest):
    try:
        result = await plaid_service.exchange_public_token(
            public_token=body.public_token,
            institution_id=body.institution_id,
            institution_name=body.institution_name,
        )
        return result
    except Exception as e:
        logger.error("Failed to exchange token", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/accounts", response_model=list[AccountResponse])
async def list_accounts():
    return await plaid_service.get_linked_accounts()


@router.delete("/accounts/{item_id}")
async def remove_account(item_id: str):
    removed = await plaid_service.remove_item(item_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"status": "removed", "item_id": item_id}


@router.post("/sync/{item_id}", response_model=SyncResult)
async def sync_item(item_id: str):
    """Manually trigger a sync for a specific item."""
    try:
        txn_result = await plaid_service.sync_transactions(item_id)
        balances_updated = await plaid_service.sync_balances(item_id)

        return SyncResult(
            transactions_added=txn_result["transactions_added"],
            transactions_modified=txn_result["transactions_modified"],
            transactions_removed=txn_result["transactions_removed"],
            accounts_updated=balances_updated,
            balances_updated=balances_updated,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to sync item {item_id}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync-all")
async def sync_all():
    """Manually trigger a sync for all linked items."""
    results = await plaid_service.sync_all_items()
    return {"results": results}
