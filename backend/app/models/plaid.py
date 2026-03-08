from pydantic import BaseModel


class LinkTokenResponse(BaseModel):
    link_token: str
    expiration: str


class ExchangeTokenRequest(BaseModel):
    public_token: str
    institution_id: str | None = None
    institution_name: str | None = None


class ExchangeTokenResponse(BaseModel):
    item_id: str
    accounts_linked: int


class AccountResponse(BaseModel):
    id: str
    item_id: str
    account_id: str
    name: str
    official_name: str | None = None
    type: str
    subtype: str | None = None
    mask: str | None = None
    institution_id: str | None = None
    institution_name: str | None = None


class SyncResult(BaseModel):
    transactions_added: int
    transactions_modified: int
    transactions_removed: int
    accounts_updated: int
    balances_updated: int


class InvestmentSyncResult(BaseModel):
    holdings_updated: int
    securities_updated: int
