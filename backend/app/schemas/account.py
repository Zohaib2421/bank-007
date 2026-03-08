from datetime import datetime


def account_schema(
    item_id: str,
    account_id: str,
    name: str,
    official_name: str | None,
    account_type: str,
    subtype: str | None,
    mask: str | None,
    institution_id: str | None,
    institution_name: str | None,
) -> dict:
    return {
        "item_id": item_id,
        "account_id": account_id,
        "name": name,
        "official_name": official_name,
        "type": account_type,
        "subtype": subtype,
        "mask": mask,
        "institution_id": institution_id,
        "institution_name": institution_name,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


def access_token_schema(
    item_id: str,
    encrypted_access_token: str,
    institution_id: str | None,
    institution_name: str | None,
    cursor: str | None = None,
) -> dict:
    return {
        "item_id": item_id,
        "encrypted_access_token": encrypted_access_token,
        "institution_id": institution_id,
        "institution_name": institution_name,
        "transaction_cursor": cursor,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
