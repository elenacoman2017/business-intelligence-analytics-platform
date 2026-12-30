"""
Automated Tests: Synthetic Business Data Generator
===================================================

Purpose
-------
Verify that the synthetic business data generator creates
consistent, reproducible and correctly related datasets.

The tests use small temporary datasets rather than the full
project datasets.

Run from the project root:

    python -m pytest tests/test_synthetic_business_data.py -v
"""

import numpy as np
import pandas as pd
import pytest

from src.data.generate_synthetic_business_data import (
    generate_synthetic_business_data,
)


# ============================================================
# 1. SHARED TEST DATA
# ============================================================

@pytest.fixture
def generated_data(tmp_path):
    """
    Generate a small dataset for use across the tests.

    tmp_path is a temporary directory managed by pytest.
    Test files are kept separate from the project's real data.
    """

    return generate_synthetic_business_data(
        output_dir=tmp_path / "test_data",
        seed=42,
        order_count=30,
        customer_count=10,
    )


# ============================================================
# 2. DATASET STRUCTURE
# ============================================================

def test_all_six_datasets_are_generated(generated_data):
    """Verify that all six expected datasets are returned."""

    expected_datasets = {
        "customers",
        "products",
        "orders",
        "order_items",
        "payments",
        "fulfilment_events",
    }

    assert set(generated_data.keys()) == expected_datasets


def test_expected_record_counts(generated_data):
    """Verify the configured customer and order counts."""

    assert len(generated_data["customers"]) == 10
    assert len(generated_data["products"]) == 30
    assert len(generated_data["orders"]) == 30

    assert len(generated_data["order_items"]) >= 30
    assert len(generated_data["payments"]) == 30

    assert len(generated_data["fulfilment_events"]) >= 30


def test_required_columns_are_present(generated_data):
    """Verify that each dataset has its required columns."""

    expected_columns = {
        "customers": [
            "customer_id",
            "registration_date",
            "region",
        ],
        "products": [
            "product_id",
            "product_name",
            "category",
            "unit_cost",
            "list_price",
        ],
        "orders": [
            "order_id",
            "customer_id",
            "order_date",
            "region",
            "sales_channel",
            "order_status",
        ],
        "order_items": [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
            "unit_price",
            "unit_cost",
            "discount_rate",
            "line_revenue",
            "line_cost",
            "gross_profit",
        ],
        "payments": [
            "transaction_id",
            "order_id",
            "transaction_date",
            "payment_method",
            "payment_status",
            "transaction_amount",
            "failed_attempts",
            "billing_shipping_mismatch",
            "unusual_location",
            "fraud_label",
        ],
        "fulfilment_events": [
            "event_id",
            "order_id",
            "activity",
            "event_timestamp",
        ],
    }

    for dataset_name, columns in expected_columns.items():

        actual_columns = generated_data[
            dataset_name
        ].columns.tolist()

        assert actual_columns == columns


# ============================================================
# 3. IDENTIFIER AND RELATIONSHIP VALIDATION
# ============================================================

def test_primary_identifiers_are_unique(generated_data):
    """Verify that primary identifiers are unique."""

    identifier_columns = {
        "customers": "customer_id",
        "products": "product_id",
        "orders": "order_id",
        "order_items": "order_item_id",
        "payments": "transaction_id",
        "fulfilment_events": "event_id",
    }

    for dataset_name, identifier in identifier_columns.items():

        dataframe = generated_data[dataset_name]

        assert dataframe[identifier].notna().all()
        assert dataframe[identifier].is_unique


def test_foreign_keys_reference_existing_records(generated_data):
    """Verify that all foreign keys have valid references."""

    customers = generated_data["customers"]
    products = generated_data["products"]
    orders = generated_data["orders"]
    order_items = generated_data["order_items"]
    payments = generated_data["payments"]
    events = generated_data["fulfilment_events"]

    assert orders["customer_id"].isin(
        customers["customer_id"]
    ).all()

    assert order_items["order_id"].isin(
        orders["order_id"]
    ).all()

    assert order_items["product_id"].isin(
        products["product_id"]
    ).all()

    assert payments["order_id"].isin(
        orders["order_id"]
    ).all()

    assert events["order_id"].isin(
        orders["order_id"]
    ).all()


def test_no_required_fields_are_missing(generated_data):
    """Verify that generated records contain no missing values."""

    for dataset_name, dataframe in generated_data.items():

        assert not dataframe.isna().any().any(), (
            f"Missing values found in {dataset_name}."
        )


# ============================================================
# 4. DATE VALIDATION
# ============================================================

def test_order_dates_are_within_historical_period(generated_data):
    """Verify that all order dates fall within 2023 to 2025."""

    orders = generated_data["orders"]

    assert (
        orders["order_date"] >= pd.Timestamp("2023-01-01")
    ).all()

    assert (
        orders["order_date"] <= pd.Timestamp("2025-12-31")
    ).all()


def test_customers_register_before_their_orders(generated_data):
    """Verify that customers register on or before their orders."""

    customers = generated_data["customers"]
    orders = generated_data["orders"]

    merged = orders.merge(
        customers[
            ["customer_id", "registration_date"]
        ],
        on="customer_id",
        how="left",
        validate="many_to_one",
    )

    assert (
        merged["registration_date"] <= merged["order_date"]
    ).all()


def test_payment_dates_follow_order_dates(generated_data):
    """Verify that payment transactions occur after order placement."""

    orders = generated_data["orders"]
    payments = generated_data["payments"]

    merged = payments.merge(
        orders[["order_id", "order_date"]],
        on="order_id",
        how="left",
        validate="one_to_one",
    )

    assert (
        merged["transaction_date"] >= merged["order_date"]
    ).all()

    assert (
        merged["transaction_date"]
        <= merged["order_date"] + pd.Timedelta(days=1)
    ).all()


# ============================================================
# 5. FINANCIAL VALIDATION
# ============================================================

def test_order_item_financial_calculations(generated_data):
    """Verify revenue, cost and gross profit calculations."""

    items = generated_data["order_items"]

    expected_revenue = (
        items["quantity"]
        * items["unit_price"]
        * (1 - items["discount_rate"])
    ).round(2)

    expected_cost = (
        items["quantity"]
        * items["unit_cost"]
    ).round(2)

    expected_profit = (
        expected_revenue - expected_cost
    ).round(2)

    assert np.allclose(
        items["line_revenue"],
        expected_revenue,
    )

    assert np.allclose(
        items["line_cost"],
        expected_cost,
    )

    assert np.allclose(
        items["gross_profit"],
        expected_profit,
    )


def test_order_item_values_are_valid(generated_data):
    """Verify positive quantities and valid financial inputs."""

    items = generated_data["order_items"]

    assert (items["quantity"] > 0).all()

    assert (items["unit_price"] >= 0).all()

    assert (items["unit_cost"] >= 0).all()

    assert items["discount_rate"].between(
        0,
        1,
    ).all()


def test_payment_amounts_reconcile_with_order_totals(generated_data):
    """Verify payment amounts against associated order totals."""

    items = generated_data["order_items"]
    payments = generated_data["payments"]

    order_totals = (
        items
        .groupby("order_id")["line_revenue"]
        .sum()
        .round(2)
    )

    payment_totals = payments.set_index(
        "order_id"
    )["transaction_amount"].sort_index()

    order_totals = order_totals.sort_index()

    assert np.allclose(
        payment_totals.values,
        order_totals.values,
    )


# ============================================================
# 6. PAYMENT AND ORDER STATUS VALIDATION
# ============================================================

def test_payment_status_matches_order_status(generated_data):
    """Verify the documented order and payment status mapping."""

    orders = generated_data["orders"]
    payments = generated_data["payments"]

    merged = orders.merge(
        payments[
            ["order_id", "payment_status"]
        ],
        on="order_id",
        how="left",
        validate="one_to_one",
    )

    expected_mapping = {
        "delivered": "paid",
        "returned": "refunded",
        "cancelled": "failed",
    }

    for order_status, payment_status in expected_mapping.items():

        matching_rows = merged[
            merged["order_status"] == order_status
        ]

        assert (
            matching_rows["payment_status"] == payment_status
        ).all()


# ============================================================
# 7. SYNTHETIC FRAUD LABEL VALIDATION
# ============================================================

def test_synthetic_fraud_indicators_are_valid(generated_data):
    """Verify binary risk indicators and synthetic labels."""

    payments = generated_data["payments"]

    binary_columns = [
        "billing_shipping_mismatch",
        "unusual_location",
        "fraud_label",
    ]

    for column in binary_columns:

        assert payments[column].isin(
            [0, 1]
        ).all()

    assert (
        payments["failed_attempts"] >= 0
    ).all()

    # A positive synthetic label must have at least one
    # documented risk indicator or multiple failed attempts.
    positive_labels = payments[
        payments["fraud_label"] == 1
    ]

    if not positive_labels.empty:

        risk_evidence = (
            (positive_labels["failed_attempts"] >= 2)
            | (positive_labels["billing_shipping_mismatch"] == 1)
            | (positive_labels["unusual_location"] == 1)
        )

        assert risk_evidence.all()


# ============================================================
# 8. FULFILMENT EVENT VALIDATION
# ============================================================

def test_fulfilment_event_sequences_match_order_status(generated_data):
    """Verify the expected operational sequence for each order."""

    orders = generated_data["orders"]
    events = generated_data["fulfilment_events"]

    event_groups = {
        order_id: group["activity"].tolist()
        for order_id, group in events.groupby("order_id")
    }

    expected_sequences = {
        "cancelled": [
            "order_placed",
            "payment_failed",
            "order_cancelled",
        ],
        "delivered": [
            "order_placed",
            "payment_confirmed",
            "picking_started",
            "dispatched",
            "delivered",
        ],
        "returned": [
            "order_placed",
            "payment_confirmed",
            "picking_started",
            "dispatched",
            "delivered",
            "return_requested",
            "refund_processed",
        ],
    }

    for _, order in orders.iterrows():

        actual_sequence = event_groups[
            order["order_id"]
        ]

        expected_sequence = expected_sequences[
            order["order_status"]
        ]

        assert actual_sequence == expected_sequence


def test_fulfilment_events_are_chronological(generated_data):
    """Verify that event timestamps are ordered for each order."""

    events = generated_data["fulfilment_events"]

    for order_id, group in events.groupby("order_id"):

        timestamps = group["event_timestamp"]

        assert timestamps.is_monotonic_increasing, (
            f"Incorrect event sequence for {order_id}."
        )


# ============================================================
# 9. REPRODUCIBILITY
# ============================================================

def test_same_seed_produces_identical_datasets(tmp_path):
    """
    Verify that using the same random seed produces
    identical datasets.
    """

    first_datasets = generate_synthetic_business_data(
        output_dir=tmp_path / "first",
        seed=42,
        order_count=30,
        customer_count=10,
    )

    second_datasets = generate_synthetic_business_data(
        output_dir=tmp_path / "second",
        seed=42,
        order_count=30,
        customer_count=10,
    )

    for dataset_name in first_datasets:

        pd.testing.assert_frame_equal(
            first_datasets[dataset_name],
            second_datasets[dataset_name],
        )


# ============================================================
# 10. FILE PROTECTION
# ============================================================

def test_existing_files_are_not_overwritten_by_default(tmp_path):
    """Verify that existing CSV files are protected."""

    output_dir = tmp_path / "protected_data"

    output_dir.mkdir()

    existing_file = output_dir / "customers.csv"

    original_content = "existing test content"

    existing_file.write_text(
        original_content,
        encoding="utf-8",
    )

    with pytest.raises(FileExistsError):

        generate_synthetic_business_data(
            output_dir=output_dir,
            seed=42,
            order_count=10,
            customer_count=5,
        )

    assert existing_file.read_text(
        encoding="utf-8"
    ) == original_content


# ============================================================
# 11. INPUT VALIDATION
# ============================================================

def test_zero_orders_are_rejected(tmp_path):
    """Verify that invalid order counts are rejected."""

    with pytest.raises(ValueError):

        generate_synthetic_business_data(
            output_dir=tmp_path / "invalid",
            order_count=0,
            customer_count=5,
        )


def test_invalid_seed_type_is_rejected(tmp_path):
    """Verify that a non-integer random seed is rejected."""

    with pytest.raises(TypeError):

        generate_synthetic_business_data(
            output_dir=tmp_path / "invalid",
            seed="invalid",
            order_count=10,
            customer_count=5,
        )
