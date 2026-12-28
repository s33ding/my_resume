"""
Lambda handler for the accomplishments API.

Routes:
  GET /accomplishments        -> list all accomplishments (sorted by date desc)
  GET /accomplishments/{id}   -> fetch a single accomplishment by id
"""

import json
import os
from decimal import Decimal

import boto3

TABLE_NAME = os.environ.get("ACCOMPLISHMENTS_TABLE", "s33ding-accomplishments")

_dynamodb = boto3.resource("dynamodb")
_table = _dynamodb.Table(TABLE_NAME)

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
}


class _DecimalEncoder(json.JSONEncoder):
    """DynamoDB returns numbers as Decimal; make them JSON serializable."""

    def default(self, o):
        if isinstance(o, Decimal):
            return int(o) if o % 1 == 0 else float(o)
        return super().default(o)


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, cls=_DecimalEncoder),
    }


def _get_one(accomplishment_id):
    result = _table.get_item(Key={"id": accomplishment_id})
    item = result.get("Item")
    if not item:
        return _response(404, {"message": "Accomplishment not found"})
    return _response(200, item)


def _list_all():
    items = []
    scan_kwargs = {}
    while True:
        result = _table.scan(**scan_kwargs)
        items.extend(result.get("Items", []))
        last_key = result.get("LastEvaluatedKey")
        if not last_key:
            break
        scan_kwargs["ExclusiveStartKey"] = last_key

    # Sort by date descending (most recent first); blanks go last
    items.sort(key=lambda x: x.get("date", ""), reverse=True)
    return _response(200, {"count": len(items), "items": items})


def lambda_handler(event, context):
    path_params = event.get("pathParameters") or {}
    accomplishment_id = path_params.get("id")

    try:
        if accomplishment_id:
            return _get_one(accomplishment_id)
        return _list_all()
    except Exception as exc:  # noqa: BLE001 - surface error as 500
        print(
            f"accomplishments error: {exc}"
        )  # CloudWatch only; the public response carries no detail
        return _response(500, {"message": "Internal server error"})
