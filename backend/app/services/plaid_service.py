import json
import logging

import plaid
from plaid.api import plaid_api
from plaid.model.country_code import CountryCode
from plaid.model.investments_holdings_get_request import (
    InvestmentsHoldingsGetRequest,
)
from plaid.model.item_public_token_exchange_request import (
    ItemPublicTokenExchangeRequest,
)
from plaid.model.item_remove_request import ItemRemoveRequest
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import (
    LinkTokenCreateRequestUser,
)
from plaid.model.products import Products
from plaid.model.transactions_sync_request import TransactionsSyncRequest

from app.config import settings
from app.database import get_db
from app.schemas.account import access_token_schema, account_schema
from app.schemas.balance import balance_schema
from app.schemas.investment import holding_schema, security_schema
from app.schemas.transaction import transaction_schema
from app.services.encryption import decrypt, encrypt

logger = logging.getLogger(__name__)

PLAID_ENV_MAP = {
    "sandbox": plaid.Environment.Sandbox,
    "production": plaid.Environment.Production,
}


def _get_client() -> plaid_api.PlaidApi:
    configuration = plaid.Configuration(
        host=PLAID_ENV_MAP.get(settings.plaid_env, plaid.Environment.Sandbox),
        api_key={
            "clientId": settings.plaid_client_id,
            "secret": settings.plaid_secret,
        },
    )
    api_client = plaid.ApiClient(configuration)
    return plaid_api.PlaidApi(api_client)


async def create_link_token(user_id: str = "default_user") -> dict:
    client = _get_client()
    request = LinkTokenCreateRequest(
        user=LinkTokenCreateRequestUser(client_user_id=user_id),
        client_name="Bank-007",
        products=[Products("auth"), Products("transactions")],
        country_codes=[CountryCode("US")],
        language="en",
    )
    response = client.link_token_create(request)
    return {
        "link_token": response["link_token"],
        "expiration": response["expiration"],
    }


async def exchange_public_token(
    public_token: str,
    institution_id: str | None = None,
    institution_name: str | None = None,
) -> dict:
    """Exchange a Plaid Link public token for an access token and persist it."""
    client = _get_client()
    db = get_db()

    exchange_request = ItemPublicTokenExchangeRequest(
        public_token=public_token
    )
    exchange_response = client.item_public_token_exchange(exchange_request)
    access_token = exchange_response["access_token"]
    item_id = exchange_response["item_id"]

    encrypted_token = encrypt(access_token)
    token_doc = access_token_schema(
        item_id=item_id,
        encrypted_access_token=encrypted_token,
        institution_id=institution_id,
        institution_name=institution_name,
    )
    await db.access_tokens.update_one(
        {"item_id": item_id}, {"$set": token_doc}, upsert=True
    )

    accounts_linked = await _sync_accounts(client, access_token, item_id, institution_id, institution_name)

    return {"item_id": item_id, "accounts_linked": accounts_linked}


async def _sync_accounts(
    client: plaid_api.PlaidApi,
    access_token: str,
    item_id: str,
    institution_id: str | None,
    institution_name: str | None,
) -> int:
    """Fetch accounts from Plaid and upsert into MongoDB."""
    from plaid.model.accounts_get_request import AccountsGetRequest

    db = get_db()
    request = AccountsGetRequest(access_token=access_token)
    response = client.accounts_get(request)
    accounts = response["accounts"]

    for acct in accounts:
        doc = account_schema(
            item_id=item_id,
            account_id=acct["account_id"],
            name=acct["name"],
            official_name=acct.get("official_name"),
            account_type=str(acct["type"]),
            subtype=str(acct.get("subtype")) if acct.get("subtype") else None,
            mask=acct.get("mask"),
            institution_id=institution_id,
            institution_name=institution_name,
        )
        await db.accounts.update_one(
            {"account_id": acct["account_id"]}, {"$set": doc}, upsert=True
        )

    return len(accounts)


async def get_linked_accounts() -> list[dict]:
    db = get_db()
    cursor = db.accounts.find({}, {"_id": 1, "item_id": 1, "account_id": 1,
                                    "name": 1, "official_name": 1, "type": 1,
                                    "subtype": 1, "mask": 1, "institution_id": 1,
                                    "institution_name": 1})
    accounts = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        accounts.append(doc)
    return accounts


async def remove_item(item_id: str) -> bool:
    """Remove a Plaid item and all associated data."""
    db = get_db()
    token_doc = await db.access_tokens.find_one({"item_id": item_id})
    if not token_doc:
        return False

    try:
        access_token = decrypt(token_doc["encrypted_access_token"])
        client = _get_client()
        request = ItemRemoveRequest(access_token=access_token)
        client.item_remove(request)
    except Exception:
        logger.warning("Failed to remove item from Plaid (may already be removed)", exc_info=True)

    account_ids = []
    async for acct in db.accounts.find({"item_id": item_id}, {"account_id": 1}):
        account_ids.append(acct["account_id"])

    await db.accounts.delete_many({"item_id": item_id})
    await db.access_tokens.delete_one({"item_id": item_id})
    if account_ids:
        await db.transactions.delete_many({"account_id": {"$in": account_ids}})
        await db.balances.delete_many({"account_id": {"$in": account_ids}})
        await db.holdings.delete_many({"account_id": {"$in": account_ids}})

    return True


async def sync_transactions(item_id: str) -> dict:
    """
    Use Plaid's /transactions/sync to incrementally fetch new transactions.
    Maintains a cursor per item for efficient pagination.
    """
    db = get_db()
    token_doc = await db.access_tokens.find_one({"item_id": item_id})
    if not token_doc:
        raise ValueError(f"No access token found for item {item_id}")

    access_token = decrypt(token_doc["encrypted_access_token"])
    cursor = token_doc.get("transaction_cursor")
    client = _get_client()

    added = []
    modified = []
    removed = []
    has_more = True

    while has_more:
        kwargs = {"access_token": access_token}
        if cursor:
            kwargs["cursor"] = cursor
        request = TransactionsSyncRequest(**kwargs)
        response = client.transactions_sync(request)

        added.extend(response["added"])
        modified.extend(response["modified"])
        removed.extend(response["removed"])

        cursor = response["next_cursor"]
        has_more = response["has_more"]

    for txn in added:
        pfc = None
        if txn.get("personal_finance_category"):
            pfc = txn["personal_finance_category"].to_dict()
        doc = transaction_schema(
            account_id=txn["account_id"],
            transaction_id=txn["transaction_id"],
            amount=txn["amount"],
            date=str(txn["date"]),
            name=txn["name"],
            merchant_name=txn.get("merchant_name"),
            category=txn.get("category"),
            personal_finance_category=pfc,
            pending=txn["pending"],
            iso_currency_code=txn.get("iso_currency_code"),
        )
        await db.transactions.update_one(
            {"transaction_id": txn["transaction_id"]}, {"$set": doc}, upsert=True
        )

    for txn in modified:
        pfc = None
        if txn.get("personal_finance_category"):
            pfc = txn["personal_finance_category"].to_dict()
        await db.transactions.update_one(
            {"transaction_id": txn["transaction_id"]},
            {"$set": {
                "amount": txn["amount"],
                "date": str(txn["date"]),
                "name": txn["name"],
                "merchant_name": txn.get("merchant_name"),
                "category": txn.get("category"),
                "personal_finance_category": pfc,
                "pending": txn["pending"],
            }},
        )

    for txn in removed:
        txn_id = txn["transaction_id"] if isinstance(txn, dict) else txn.transaction_id
        await db.transactions.delete_one({"transaction_id": txn_id})

    await db.access_tokens.update_one(
        {"item_id": item_id},
        {"$set": {"transaction_cursor": cursor}},
    )

    return {
        "transactions_added": len(added),
        "transactions_modified": len(modified),
        "transactions_removed": len(removed),
    }


async def sync_balances(item_id: str) -> int:
    """Fetch current balances for all accounts under an item."""
    from plaid.model.accounts_balance_get_request import AccountsBalanceGetRequest

    db = get_db()
    token_doc = await db.access_tokens.find_one({"item_id": item_id})
    if not token_doc:
        raise ValueError(f"No access token found for item {item_id}")

    access_token = decrypt(token_doc["encrypted_access_token"])
    client = _get_client()

    request = AccountsBalanceGetRequest(access_token=access_token)
    response = client.accounts_balance_get(request)

    count = 0
    for acct in response["accounts"]:
        balances = acct["balances"]
        doc = balance_schema(
            account_id=acct["account_id"],
            current=balances.get("current"),
            available=balances.get("available"),
            limit=balances.get("limit"),
            iso_currency_code=balances.get("iso_currency_code"),
        )
        await db.balances.insert_one(doc)
        count += 1

    return count


async def sync_investments(item_id: str) -> dict:
    """Fetch investment holdings and securities for an item."""
    db = get_db()
    token_doc = await db.access_tokens.find_one({"item_id": item_id})
    if not token_doc:
        raise ValueError(f"No access token found for item {item_id}")

    access_token = decrypt(token_doc["encrypted_access_token"])
    client = _get_client()

    request = InvestmentsHoldingsGetRequest(access_token=access_token)

    try:
        response = client.investments_holdings_get(request)
    except plaid.ApiException as e:
        error = json.loads(e.body)
        if error.get("error_code") == "PRODUCTS_NOT_SUPPORTED":
            return {"holdings_updated": 0, "securities_updated": 0}
        raise

    holdings_count = 0
    for h in response["holdings"]:
        doc = holding_schema(
            account_id=h["account_id"],
            security_id=h["security_id"],
            quantity=h["quantity"],
            institution_price=h["institution_price"],
            institution_value=h["institution_value"],
            cost_basis=h.get("cost_basis"),
            iso_currency_code=h.get("iso_currency_code"),
        )
        await db.holdings.update_one(
            {"account_id": h["account_id"], "security_id": h["security_id"]},
            {"$set": doc},
            upsert=True,
        )
        holdings_count += 1

    securities_count = 0
    for s in response["securities"]:
        doc = security_schema(
            security_id=s["security_id"],
            name=s.get("name"),
            ticker_symbol=s.get("ticker_symbol"),
            security_type=s.get("type"),
            close_price=s.get("close_price"),
            iso_currency_code=s.get("iso_currency_code"),
        )
        await db.securities.update_one(
            {"security_id": s["security_id"]}, {"$set": doc}, upsert=True
        )
        securities_count += 1

    return {"holdings_updated": holdings_count, "securities_updated": securities_count}


async def sync_all_items() -> list[dict]:
    """
    Sync transactions, balances, and investments for all linked items.
    Called by the daily scheduled job.
    """
    db = get_db()
    results = []
    async for token_doc in db.access_tokens.find():
        item_id = token_doc["item_id"]
        result = {"item_id": item_id}
        try:
            txn_result = await sync_transactions(item_id)
            result.update(txn_result)

            balances_updated = await sync_balances(item_id)
            result["balances_updated"] = balances_updated
            result["accounts_updated"] = balances_updated

            inv_result = await sync_investments(item_id)
            result.update(inv_result)

        except Exception:
            logger.error(f"Failed to sync item {item_id}", exc_info=True)
            result["error"] = True

        results.append(result)

    return results
