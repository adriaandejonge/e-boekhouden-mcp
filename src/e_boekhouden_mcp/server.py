"""MCP server wrapping the e-boekhouden.nl REST API."""

import json
import os
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

from .client import EBoekhoudenClient

mcp = FastMCP("e-boekhouden")

_instance: Optional[EBoekhoudenClient] = None


def _get_client() -> EBoekhoudenClient:
    global _instance
    if _instance is None:
        token = os.environ.get("EBOEKHOUDEN_ACCESS_TOKEN", "")
        if not token:
            raise RuntimeError("EBOEKHOUDEN_ACCESS_TOKEN environment variable is required")
        _instance = EBoekhoudenClient(
            access_token=token,
            source=os.environ.get("EBOEKHOUDEN_SOURCE", "MCP"),
        )
    return _instance


# ---------------------------------------------------------------------------
# Session
# ---------------------------------------------------------------------------


@mcp.tool()
def logout() -> str:
    """End the current API session."""
    global _instance
    _get_client().delete("/v1/session")
    _get_client().invalidate()
    return "Session ended"


# ---------------------------------------------------------------------------
# Administration
# ---------------------------------------------------------------------------


@mcp.tool()
def list_administrations(limit: int = 100, offset: int = 0) -> Any:
    """List all administrations accessible with this API token."""
    return _get_client().get("/v1/administration", {"limit": limit, "offset": offset})


@mcp.tool()
def list_linked_administrations(limit: int = 100, offset: int = 0) -> Any:
    """List administrations directly linked to this API token."""
    return _get_client().get("/v1/administration/linked", {"limit": limit, "offset": offset})


# ---------------------------------------------------------------------------
# Cost Centers
# ---------------------------------------------------------------------------


@mcp.tool()
def list_cost_centers(
    description: Optional[str] = None,
    parent_id: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    List cost centers.
    Filter strings support operators: [eq]value, [like]%value%, [gt]value, [lt]value.
    """
    return _get_client().get(
        "/v1/costcenter",
        {"limit": limit, "offset": offset, "description": description, "parentId": parent_id},
    )


@mcp.tool()
def get_cost_center(id: int) -> Any:
    """Get a cost center by ID."""
    return _get_client().get(f"/v1/costcenter/{id}")


@mcp.tool()
def create_cost_center(description: str, parent_id: Optional[int] = None, active: bool = True) -> Any:
    """Create a cost center. description max 50 chars."""
    return _get_client().post(
        "/v1/costcenter",
        {"description": description, "parentId": parent_id, "active": active},
    )


@mcp.tool()
def update_cost_center(
    id: int,
    description: Optional[str] = None,
    active: Optional[bool] = None,
) -> str:
    """Update a cost center. Only provided fields are changed."""
    _get_client().patch(f"/v1/costcenter/{id}", {"description": description, "active": active})
    return "Updated"


@mcp.tool()
def delete_cost_center(id: int) -> str:
    """Delete a cost center by ID."""
    _get_client().delete(f"/v1/costcenter/{id}")
    return "Deleted"


# ---------------------------------------------------------------------------
# Email Templates
# ---------------------------------------------------------------------------


@mcp.tool()
def list_email_templates(limit: int = 100, offset: int = 0) -> Any:
    """List email templates usable for invoices, quotes, and mailings."""
    return _get_client().get("/v1/emailtemplate", {"limit": limit, "offset": offset})


# ---------------------------------------------------------------------------
# Relations (customers / suppliers)
# ---------------------------------------------------------------------------


@mcp.tool()
def list_relations(
    name: Optional[str] = None,
    code: Optional[str] = None,
    type: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    List relations.
    type: B = supplier (crediteur), P = customer (debiteur).
    Filter strings support operators: [eq]value, [like]%value%.
    """
    return _get_client().get(
        "/v1/relation",
        {"limit": limit, "offset": offset, "name": name, "code": code, "type": type},
    )


@mcp.tool()
def get_relation(id: int) -> Any:
    """Get a relation by ID."""
    return _get_client().get(f"/v1/relation/{id}")


@mcp.tool()
def create_relation(
    type: str,
    name: str,
    code: Optional[str] = None,
    gender: Optional[str] = None,
    address: Optional[str] = None,
    postal_code: Optional[str] = None,
    city: Optional[str] = None,
    email: Optional[str] = None,
    email_invoice: Optional[str] = None,
    iban: Optional[str] = None,
    term_of_payment: Optional[int] = None,
    company_registration_number: Optional[str] = None,
) -> Any:
    """
    Create a relation.
    type: B = supplier, P = customer.
    gender: M = male, F = female, U = unknown / company.
    """
    return _get_client().post(
        "/v1/relation",
        {
            "type": type,
            "name": name,
            "code": code,
            "gender": gender,
            "address": address,
            "postalCode": postal_code,
            "city": city,
            "email": email,
            "emailInvoice": email_invoice,
            "iban": iban,
            "termOfPayment": term_of_payment,
            "companyRegistrationNumber": company_registration_number,
        },
    )


@mcp.tool()
def update_relation(
    id: int,
    name: Optional[str] = None,
    code: Optional[str] = None,
    gender: Optional[str] = None,
    address: Optional[str] = None,
    postal_code: Optional[str] = None,
    city: Optional[str] = None,
    email: Optional[str] = None,
    email_invoice: Optional[str] = None,
    iban: Optional[str] = None,
    term_of_payment: Optional[int] = None,
) -> str:
    """Update a relation. Only provided fields are changed."""
    _get_client().patch(
        f"/v1/relation/{id}",
        {
            "name": name,
            "code": code,
            "gender": gender,
            "address": address,
            "postalCode": postal_code,
            "city": city,
            "email": email,
            "emailInvoice": email_invoice,
            "iban": iban,
            "termOfPayment": term_of_payment,
        },
    )
    return "Updated"


# ---------------------------------------------------------------------------
# Ledgers
# ---------------------------------------------------------------------------


@mcp.tool()
def list_ledgers(
    code: Optional[str] = None,
    description: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    List ledger accounts (grootboekrekeningen).
    Filter strings support operators: [eq]value, [like]%value%.
    """
    return _get_client().get(
        "/v1/ledger",
        {"limit": limit, "offset": offset, "code": code, "description": description},
    )


@mcp.tool()
def get_ledger(id: int) -> Any:
    """Get a ledger account by ID."""
    return _get_client().get(f"/v1/ledger/{id}")


@mcp.tool()
def create_ledger(code: str, description: str, category: str, group: str) -> Any:
    """Create a ledger account."""
    return _get_client().post(
        "/v1/ledger",
        {"code": code, "description": description, "category": category, "group": group},
    )


@mcp.tool()
def update_ledger(
    id: int,
    code: Optional[str] = None,
    description: Optional[str] = None,
    group: Optional[str] = None,
) -> str:
    """Update a ledger account. Only provided fields are changed."""
    _get_client().patch(f"/v1/ledger/{id}", {"code": code, "description": description, "group": group})
    return "Updated"


# ---------------------------------------------------------------------------
# Products / Services
# ---------------------------------------------------------------------------


@mcp.tool()
def list_products(
    code: Optional[str] = None,
    description: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    List products and services.
    Filter strings support operators: [eq]value, [like]%value%.
    """
    return _get_client().get(
        "/v1/product",
        {"limit": limit, "offset": offset, "code": code, "description": description},
    )


@mcp.tool()
def get_product(id: int) -> Any:
    """Get a product by ID."""
    return _get_client().get(f"/v1/product/{id}")


@mcp.tool()
def create_product(
    code: str,
    description: str,
    price_excl: float,
    vat_code: str,
    ledger_id: int,
    unit_id: Optional[int] = None,
) -> Any:
    """
    Create a product or service.
    Common vat_code values: HOOG_VERK_21, LAAG_VERK_9, GEEN, BU_EU_VERK, ICP_VERK.
    """
    return _get_client().post(
        "/v1/product",
        {
            "code": code,
            "description": description,
            "priceExcl": price_excl,
            "vatCode": vat_code,
            "ledgerId": ledger_id,
            "unitId": unit_id,
        },
    )


@mcp.tool()
def update_product(
    id: int,
    code: Optional[str] = None,
    description: Optional[str] = None,
    price_excl: Optional[float] = None,
    price_incl: Optional[float] = None,
    vat_code: Optional[str] = None,
    ledger_id: Optional[int] = None,
    unit_id: Optional[int] = None,
) -> str:
    """Update a product. Only provided fields are changed."""
    _get_client().patch(
        f"/v1/product/{id}",
        {
            "code": code,
            "description": description,
            "priceExcl": price_excl,
            "priceIncl": price_incl,
            "vatCode": vat_code,
            "ledgerId": ledger_id,
            "unitId": unit_id,
        },
    )
    return "Updated"


# ---------------------------------------------------------------------------
# Invoices
# ---------------------------------------------------------------------------


@mcp.tool()
def list_invoices(
    invoice_number: Optional[str] = None,
    relation_id: Optional[int] = None,
    date: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    List invoices.
    date filter supports operators: [eq]2024-01-15, [gt]2024-01-01, [gte]2024-01-01, [lt]2024-12-31, [lte]2024-12-31.
    invoice_number filter supports: [eq]F2024-001, [like]F2024-%.
    """
    return _get_client().get(
        "/v1/invoice",
        {
            "limit": limit,
            "offset": offset,
            "invoiceNumber": invoice_number,
            "relationId": relation_id,
            "date": date,
        },
    )


@mcp.tool()
def get_invoice(id: int) -> Any:
    """Get an invoice by ID, including all line items."""
    return _get_client().get(f"/v1/invoice/{id}")


@mcp.tool()
def create_invoice(
    relation_id: int,
    date: str,
    items_json: str,
    invoice_number: Optional[str] = None,
    term_of_payment: int = 30,
    in_ex_vat: str = "EX",
    template_id: Optional[int] = None,
    email_template_id: Optional[int] = None,
    reference: Optional[str] = None,
    text: Optional[str] = None,
    print: bool = False,
    email_json: Optional[str] = None,
    direct_debit_json: Optional[str] = None,
    mutation_json: Optional[str] = None,
) -> Any:
    """
    Create an invoice.

    date: ISO date, e.g. "2024-01-15"
    in_ex_vat: "EX" (prices exclude VAT) or "IN" (prices include VAT)

    items_json — required JSON array of line items, e.g.:
      [{"quantity": 1.0, "description": "Consulting", "pricePerUnit": 150.0,
        "vatCode": "HOOG_VERK_21", "ledgerId": 1}]
    Optional item fields: unitId, code, productId, vatAmount, costCenterId,
      discountAmount, discountPercentage.

    email_json (optional) — send invoice by email:
      {"fromEmail": "u@example.com", "fromName": "Name", "subject": "Factuur",
       "body": "...", "attachUbl": false}

    direct_debit_json (optional):
      {"iban": "NL...", "mandateType": "O", "mandateId": "...",
       "mandateSignedDate": "2024-01-01", "name": "...", "city": "..."}

    mutation_json (optional) — link to accounting mutation:
      {"description": "...", "ledgerId": 1, "checkPaymentReference": false,
       "paymentReference": "..."}
    """
    body: dict = {
        "invoiceNumber": invoice_number,
        "relationId": relation_id,
        "date": date,
        "termOfPayment": term_of_payment,
        "inExVat": in_ex_vat,
        "templateId": template_id,
        "emailTemplateId": email_template_id,
        "reference": reference,
        "text": text,
        "print": print,
        "items": json.loads(items_json),
    }
    if email_json:
        body["email"] = json.loads(email_json)
    if direct_debit_json:
        body["directDebit"] = json.loads(direct_debit_json)
    if mutation_json:
        body["mutation"] = json.loads(mutation_json)
    return _get_client().post("/v1/invoice", body)


# ---------------------------------------------------------------------------
# Mutations (bookings / transactions)
# ---------------------------------------------------------------------------


@mcp.tool()
def list_mutations(
    invoice_number: Optional[str] = None,
    relation_id: Optional[int] = None,
    date: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    List accounting mutations (boekingen).
    date filter supports operators: [eq]2024-01-15, [gt]2024-01-01, [gte]2024-01-01, [lt]2024-12-31, [lte]2024-12-31.
    """
    return _get_client().get(
        "/v1/mutation",
        {
            "limit": limit,
            "offset": offset,
            "invoiceNumber": invoice_number,
            "relationId": relation_id,
            "date": date,
        },
    )


@mcp.tool()
def get_mutation(id: int) -> Any:
    """Get an accounting mutation by ID, including all rows."""
    return _get_client().get(f"/v1/mutation/{id}")


@mcp.tool()
def create_mutation(
    type: str,
    date: str,
    rows_json: str,
    ledger_id: Optional[int] = None,
    invoice_number: Optional[str] = None,
    term_of_payment: Optional[int] = None,
    in_ex_vat: str = "EX",
    relation_id: Optional[int] = None,
    description: Optional[str] = None,
    payment_reference: Optional[str] = None,
) -> Any:
    """
    Create an accounting mutation.

    type: mutation type as a string number — "1" through "7":
      "1" = Invoice received (inkoopfactuur)
      "2" = Invoice sent (verkoopfactuur)
      "3" = Invoice payment received
      "4" = Invoice payment sent
      "5" = Money received (bank/kas ontvangst)
      "6" = Money sent (directe betaling)
      "7" = General journal entry (memoriaal)
    date: ISO date, e.g. "2024-01-15"
    ledger_id: top-level header ledger (required by API). Use 49421171 for
      Crediteuren (type 1), 49421168 for Bankrekening ING (types 4, 5, 6).
    in_ex_vat: "EX" or "IN"

    rows_json — required JSON array of ledger rows, e.g.:
      [{"ledgerId": 1, "vatCode": "GEEN", "amount": 121.0, "description": "Consulting"}]
    For type 4 rows, include "invoiceNumber" to match the original invoice.
    """
    body: dict = {
        "type": type,
        "ledgerId": ledger_id,
        "invoiceNumber": invoice_number,
        "date": date,
        "termOfPayment": term_of_payment,
        "inExVat": in_ex_vat,
        "description": description,
        "paymentReference": payment_reference,
        "relationId": relation_id,
        "rows": json.loads(rows_json),
    }
    return _get_client().post("/v1/mutation", body)


# ---------------------------------------------------------------------------
# Members (associations / clubs only)
# ---------------------------------------------------------------------------


@mcp.tool()
def list_members(
    name: Optional[str] = None,
    member_number: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    List members. Only applicable for associations and clubs.
    Filter strings support operators: [eq]value, [like]%value%.
    """
    return _get_client().get(
        "/v1/member",
        {"limit": limit, "offset": offset, "name": name, "memberNumber": member_number},
    )


@mcp.tool()
def get_member(id: int) -> Any:
    """Get a member by ID (associations/clubs only)."""
    return _get_client().get(f"/v1/member/{id}")


@mcp.tool()
def create_member(
    name: str,
    member_number: str,
    gender: Optional[str] = None,
    email: Optional[str] = None,
    address: Optional[str] = None,
    postal_code: Optional[str] = None,
    city: Optional[str] = None,
    iban: Optional[str] = None,
) -> Any:
    """
    Create a member (associations/clubs only).
    gender: M = male, F = female, U = unknown.
    """
    return _get_client().post(
        "/v1/member",
        {
            "name": name,
            "memberNumber": member_number,
            "gender": gender,
            "email": email,
            "address": address,
            "postalCode": postal_code,
            "city": city,
            "iban": iban,
        },
    )


@mcp.tool()
def update_member(
    id: int,
    name: Optional[str] = None,
    member_number: Optional[str] = None,
    email: Optional[str] = None,
    address: Optional[str] = None,
    postal_code: Optional[str] = None,
    city: Optional[str] = None,
    iban: Optional[str] = None,
) -> str:
    """Update a member. Only provided fields are changed."""
    _get_client().patch(
        f"/v1/member/{id}",
        {
            "name": name,
            "memberNumber": member_number,
            "email": email,
            "address": address,
            "postalCode": postal_code,
            "city": city,
            "iban": iban,
        },
    )
    return "Updated"
