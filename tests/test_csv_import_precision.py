
import io
from decimal import Decimal
import pytest
from app.routes.file_operations import validate_csv_rows
from app.extensions import db
from app.database import TransactionDB


def test_csv_import_preserves_decimal_precision(
    integration_app,
    authenticated_integration_client,
    integration_category,
    tmp_path,
):
    """Verify CSV import preserves exact financial decimal values."""

    integration_app.config["UPLOAD_FOLDER"] = tmp_path

    csv_content = (
        "transaction_date,amount,category,description,type\n"
        "2026-11-19,1234.56,Integration Food,"
        "CSV Precision Test,expense\n"
    )

    # Stage 1: Upload and preview the CSV.
    response = authenticated_integration_client.post(
        "/import",
        data={
            "file": (
                io.BytesIO(csv_content.encode("utf-8")),
                "precision_test.csv",
            )
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    assert b"1234.56" in response.data

    # Stage 2: Confirm the import.
    response = authenticated_integration_client.post(
        "/import/confirm",
        follow_redirects=True,
    )

    assert response.status_code == 200

    # Stage 3: Verify the database value.
    with integration_app.app_context():
        transaction = db.session.execute(
            db.select(TransactionDB).where(
                TransactionDB.description == "CSV Precision Test"
            )
        ).scalar_one()

        assert isinstance(transaction.amount, Decimal)
        assert transaction.amount == Decimal("1234.56")
@pytest.mark.parametrize(
    "amount",
    [
        "not-a-number",
        "NaN",
        "Infinity",
        "0",
        "-100",
        "10000000000.00",
    ],
)
def test_csv_import_rejects_invalid_amounts(
    integration_app,
    integration_category,
    amount,
):
    """Verify CSV validation rejects invalid financial amounts."""

    rows = [
        {
            "transaction_date": "2026-11-19",
            "amount": amount,
            "category": "Integration Food",
            "description": "Invalid Amount Test",
            "type": "expense",
        }
    ]

    valid_rows, errors = validate_csv_rows(rows)

    assert valid_rows == []
    assert len(errors) == 1
    assert errors[0].startswith("Row 2:")

def test_csv_import_rejects_malformed_dates(
    integration_app,
    integration_category,
):
    rows = [
        {
            "transaction_date": "not-a-date",
            "amount": "100.00",
            "category": "Integration Food",
            "description": "Invalid Date Test",
            "type": "expense",
        }
    ]

    valid_rows, errors = validate_csv_rows(rows)

    assert valid_rows == []
    assert len(errors) == 1
    assert errors[0].startswith("Row 2:")


def test_csv_import_rejects_missing_columns(
    integration_app,
    authenticated_integration_client,
    tmp_path,
):
    integration_app.config["UPLOAD_FOLDER"] = tmp_path

    csv_content = (
        "transaction_date,amount,category,type\n"
        "2026-11-19,100.00,Integration Food,expense\n"
    )

    response = authenticated_integration_client.post(
        "/import",
        data={
            "file": (
                io.BytesIO(csv_content.encode("utf-8")),
                "missing_column.csv",
            )
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Invalid CSV file" in response.data