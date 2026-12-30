"""
Synthetic Business Data Generator
==================================

Purpose
-------
Generate six connected synthetic business datasets for the
Business Intelligence and Predictive Analytics Platform.

Datasets
--------
1. customers.csv
2. products.csv
3. orders.csv
4. order_items.csv
5. payments.csv
6. fulfilment_events.csv

The data is entirely synthetic and does not represent genuine
customers, businesses or financial transactions.

Reproducibility
---------------
A fixed random seed produces repeatable datasets.

Usage
-----
Run from the project root:

    python -m src.data.generate_synthetic_business_data

Or import the function:

    from src.data.generate_synthetic_business_data import (
        generate_synthetic_business_data
    )

    datasets = generate_synthetic_business_data(seed=42)

Dependencies
------------
numpy
pandas
"""

from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# 1. CONFIGURATION
# ============================================================

START_DATE = pd.Timestamp("2023-01-01")
END_DATE = pd.Timestamp("2025-12-31")

DEFAULT_SEED = 42
DEFAULT_ORDER_COUNT = 5000
DEFAULT_CUSTOMER_COUNT = 1000


# ============================================================
# 2. SYNTHETIC BUSINESS REFERENCE DATA
# ============================================================

REGIONS = [
    "London",
    "South East",
    "South West",
    "East of England",
    "West Midlands",
    "East Midlands",
    "North West",
    "Yorkshire",
    "North East",
    "Scotland",
]

PRODUCT_CATALOGUE = [
    ("Electronics", "Wireless Mouse", 18.00),
    ("Electronics", "Wireless Keyboard", 35.00),
    ("Electronics", "USB-C Hub", 42.00),
    ("Electronics", "Bluetooth Headphones", 65.00),
    ("Electronics", "Laptop Stand", 28.00),
    ("Electronics", "Webcam", 55.00),

    ("Home and Living", "Desk Lamp", 32.00),
    ("Home and Living", "Storage Box", 14.00),
    ("Home and Living", "Office Chair", 145.00),
    ("Home and Living", "Desk Organiser", 19.00),
    ("Home and Living", "Monitor Stand", 38.00),
    ("Home and Living", "LED Light Strip", 22.00),

    ("Clothing", "Cotton T-Shirt", 16.00),
    ("Clothing", "Hooded Sweatshirt", 42.00),
    ("Clothing", "Denim Jeans", 48.00),
    ("Clothing", "Winter Jacket", 95.00),
    ("Clothing", "Sports Leggings", 29.00),
    ("Clothing", "Running Socks", 12.00),

    ("Sports and Outdoors", "Yoga Mat", 25.00),
    ("Sports and Outdoors", "Resistance Bands", 18.00),
    ("Sports and Outdoors", "Water Bottle", 15.00),
    ("Sports and Outdoors", "Fitness Tracker", 85.00),
    ("Sports and Outdoors", "Training Bag", 39.00),
    ("Sports and Outdoors", "Camping Lantern", 31.00),

    ("Books and Stationery", "Notebook Set", 12.00),
    ("Books and Stationery", "Desk Planner", 17.00),
    ("Books and Stationery", "Technical Book", 35.00),
    ("Books and Stationery", "Pen Set", 9.00),
    ("Books and Stationery", "Printer Paper Pack", 8.00),
    ("Books and Stationery", "Drawing Set", 24.00),
]

SALES_CHANNELS = [
    "Website",
    "Mobile App",
    "Marketplace",
]

PAYMENT_METHODS = [
    "Debit Card",
    "Credit Card",
    "Digital Wallet",
    "Bank Transfer",
]

ORDER_STATUSES = [
    "delivered",
    "returned",
    "cancelled",
]


# ============================================================
# 3. GENERATE CUSTOMERS
# ============================================================

def generate_customers(
    rng: np.random.Generator,
    customer_count: int,
) -> pd.DataFrame:
    """
    Generate synthetic customer records.

    Customer registration dates begin before the sales period.
    This allows existing customers to make purchases from the
    beginning of the historical observation period.
    """

    registration_start = pd.Timestamp("2022-01-01")
    registration_end = pd.Timestamp("2025-09-30")

    registration_days = (
        registration_end - registration_start
    ).days

    registration_dates = [
        registration_start
        + pd.Timedelta(days=int(day))
        for day in rng.integers(
            0,
            registration_days + 1,
            size=customer_count,
        )
    ]

    customers = pd.DataFrame({
        "customer_id": [
            f"CUS{i:05d}"
            for i in range(1, customer_count + 1)
        ],
        "registration_date": registration_dates,
        "region": rng.choice(
            REGIONS,
            size=customer_count,
        ),
    })

    return customers


# ============================================================
# 4. GENERATE PRODUCTS
# ============================================================

def generate_products(
    rng: np.random.Generator,
) -> pd.DataFrame:
    """
    Generate the product catalogue.

    Unit costs are generated as a proportion of list prices.
    This allows gross profit to be calculated consistently.
    """

    products = []

    for index, (category, product_name, list_price) in enumerate(
        PRODUCT_CATALOGUE,
        start=1,
    ):

        # Generate a unit cost between 40% and 75% of list price.
        cost_percentage = rng.uniform(0.40, 0.75)

        unit_cost = round(
            list_price * cost_percentage,
            2,
        )

        products.append({
            "product_id": f"PRD{index:03d}",
            "product_name": product_name,
            "category": category,
            "unit_cost": unit_cost,
            "list_price": list_price,
        })

    return pd.DataFrame(products)


# ============================================================
# 5. GENERATE ORDER DATES
# ============================================================

def generate_order_dates(
    rng: np.random.Generator,
    order_count: int,
) -> list:
    """
    Generate dates across 36 monthly periods.

    Monthly weights introduce a modest synthetic sales pattern.
    November and December receive higher weights to demonstrate
    seasonal variation.

    These patterns are simulation assumptions, not measured
    market behaviour.
    """

    months = pd.date_range(
        start=START_DATE,
        end=END_DATE,
        freq="MS",
    )

    monthly_weights = []

    for month_number, month in enumerate(months, start=1):

        # Gradual synthetic growth over the observation period.
        growth_weight = 1.0 + (
            0.20 * (month_number - 1) / (len(months) - 1)
        )

        # Higher simulated activity in November and December.
        seasonal_weight = (
            1.35 if month.month in [11, 12]
            else 1.0
        )

        monthly_weights.append(
            growth_weight * seasonal_weight
        )

    monthly_weights = np.array(
        monthly_weights,
        dtype=float,
    )

    monthly_weights /= monthly_weights.sum()

    selected_month_indices = rng.choice(
        len(months),
        size=order_count,
        p=monthly_weights,
    )

    order_dates = []

    for month_index in selected_month_indices:

        month_start = months[month_index]

        day_number = int(
            rng.integers(
                0,
                month_start.days_in_month,
            )
        )

        order_dates.append(
            month_start + pd.Timedelta(days=day_number)
        )

    return order_dates


# ============================================================
# 6. GENERATE ORDERS
# ============================================================

def generate_orders(
    rng: np.random.Generator,
    customers: pd.DataFrame,
    order_count: int,
) -> pd.DataFrame:
    """
    Generate order headers linked to existing customers.

    Each order is assigned to a customer whose registration
    date is on or before the order date.
    """

    order_dates = generate_order_dates(
        rng,
        order_count,
    )

    # Give each customer a different synthetic purchase propensity.
    customer_weights = rng.lognormal(
        mean=0.0,
        sigma=0.8,
        size=len(customers),
    )

    orders = []

    customer_registration_dates = pd.to_datetime(
        customers["registration_date"]
    )

    for index, order_date in enumerate(order_dates, start=1):

        eligible_mask = (
            customer_registration_dates <= order_date
        )

        eligible_customers = customers.loc[
            eligible_mask
        ]

        if eligible_customers.empty:
            raise ValueError(
                f"No eligible customer found for {order_date}."
            )

        eligible_weights = customer_weights[
            eligible_mask.to_numpy()
        ]

        eligible_weights = (
            eligible_weights / eligible_weights.sum()
        )

        selected_position = int(
            rng.choice(
                len(eligible_customers),
                p=eligible_weights,
            )
        )

        customer = eligible_customers.iloc[
            selected_position
        ]

        order_status = rng.choice(
            ORDER_STATUSES,
            p=[0.88, 0.07, 0.05],
        )

        orders.append({
            "order_id": f"ORD{index:06d}",
            "customer_id": customer["customer_id"],
            "order_date": order_date,
            "region": customer["region"],
            "sales_channel": rng.choice(
                SALES_CHANNELS,
                p=[0.55, 0.30, 0.15],
            ),
            "order_status": order_status,
        })

    return pd.DataFrame(orders)


# ============================================================
# 7. GENERATE ORDER ITEMS
# ============================================================

def generate_order_items(
    rng: np.random.Generator,
    orders: pd.DataFrame,
    products: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate one or more product lines for each order.

    Financial fields are calculated from quantity, unit price,
    unit cost and discount rate.
    """

    product_weights = rng.lognormal(
        mean=0.0,
        sigma=0.6,
        size=len(products),
    )

    product_weights /= product_weights.sum()

    order_items = []
    item_number = 1

    for order_id in orders["order_id"]:

        # Each order contains between one and four products.
        item_count = int(
            rng.integers(1, 5)
        )

        selected_indices = rng.choice(
            len(products),
            size=item_count,
            replace=False,
            p=product_weights,
        )

        for product_index in selected_indices:

            product = products.iloc[product_index]

            quantity = int(
                rng.choice(
                    [1, 2, 3, 4],
                    p=[0.65, 0.22, 0.09, 0.04],
                )
            )

            unit_price = float(
                product["list_price"]
            )

            unit_cost = float(
                product["unit_cost"]
            )

            discount_rate = float(
                rng.choice(
                    [0.00, 0.05, 0.10, 0.15, 0.20],
                    p=[0.45, 0.20, 0.20, 0.10, 0.05],
                )
            )

            line_revenue = round(
                quantity
                * unit_price
                * (1 - discount_rate),
                2,
            )

            line_cost = round(
                quantity * unit_cost,
                2,
            )

            gross_profit = round(
                line_revenue - line_cost,
                2,
            )

            order_items.append({
                "order_item_id": f"ITM{item_number:07d}",
                "order_id": order_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "discount_rate": discount_rate,
                "line_revenue": line_revenue,
                "line_cost": line_cost,
                "gross_profit": gross_profit,
            })

            item_number += 1

    return pd.DataFrame(order_items)


# ============================================================
# 8. GENERATE PAYMENT RECORDS
# ============================================================

def generate_payments(
    rng: np.random.Generator,
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate one final payment record per order.

    Payment amounts represent the order's attempted transaction
    value, including orders where payment ultimately failed.

    Fraud labels are synthetic classifications derived from
    documented risk indicators and a random component.
    """

    order_totals = (
        order_items
        .groupby("order_id")["line_revenue"]
        .sum()
    )

    payments = []

    for index, order in orders.iterrows():

        order_id = order["order_id"]

        order_total = round(
            float(order_totals.loc[order_id]),
            2,
        )

        order_status = order["order_status"]

        if order_status == "delivered":
            payment_status = "paid"

        elif order_status == "returned":
            payment_status = "refunded"

        else:
            payment_status = "failed"

        # Failed orders must have at least one failed attempt.
        if payment_status == "failed":
            failed_attempts = int(
                rng.integers(1, 5)
            )
        else:
            failed_attempts = int(
                rng.choice(
                    [0, 1, 2],
                    p=[0.85, 0.12, 0.03],
                )
            )

        billing_shipping_mismatch = int(
            rng.random() < 0.06
        )

        unusual_location = int(
            rng.random() < 0.04
        )

        # Synthetic risk score.
        # The random component prevents the label from being
        # determined by one indicator alone.
        synthetic_risk_score = (
            0.25 * int(failed_attempts >= 2)
            + 0.35 * billing_shipping_mismatch
            + 0.30 * unusual_location
            + 0.30 * rng.random()
        )

        fraud_label = int(
            synthetic_risk_score >= 0.60
        )

        transaction_date = (
            pd.Timestamp(order["order_date"])
            + pd.Timedelta(
                hours=int(rng.integers(0, 24))
            )
        )

        payments.append({
            "transaction_id": f"TXN{index + 1:06d}",
            "order_id": order_id,
            "transaction_date": transaction_date,
            "payment_method": rng.choice(
                PAYMENT_METHODS,
                p=[0.40, 0.35, 0.20, 0.05],
            ),
            "payment_status": payment_status,
            "transaction_amount": order_total,
            "failed_attempts": failed_attempts,
            "billing_shipping_mismatch": billing_shipping_mismatch,
            "unusual_location": unusual_location,
            "fraud_label": fraud_label,
        })

    return pd.DataFrame(payments)


# ============================================================
# 9. GENERATE FULFILMENT EVENTS
# ============================================================

def generate_fulfilment_events(
    rng: np.random.Generator,
    orders: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate chronological operational events for each order.

    Different order statuses receive different event sequences.
    Event timestamps may extend into 2026 for orders placed near
    the end of the historical sales period.
    """

    events = []
    event_number = 1

    for _, order in orders.iterrows():

        order_id = order["order_id"]

        order_datetime = (
            pd.Timestamp(order["order_date"])
            + pd.Timedelta(
                hours=int(rng.integers(8, 21))
            )
        )

        order_status = order["order_status"]

        order_events = [
            (
                "order_placed",
                order_datetime,
            )
        ]

        if order_status == "cancelled":

            payment_failed_time = (
                order_datetime
                + pd.Timedelta(
                    minutes=int(rng.integers(1, 60))
                )
            )

            cancellation_time = (
                payment_failed_time
                + pd.Timedelta(
                    minutes=int(rng.integers(1, 120))
                )
            )

            order_events.extend([
                ("payment_failed", payment_failed_time),
                ("order_cancelled", cancellation_time),
            ])

        else:

            payment_time = (
                order_datetime
                + pd.Timedelta(
                    minutes=int(rng.integers(1, 60))
                )
            )

            picking_time = (
                payment_time
                + pd.Timedelta(
                    hours=int(rng.integers(1, 13))
                )
            )

            dispatch_time = (
                picking_time
                + pd.Timedelta(
                    hours=int(rng.integers(1, 25))
                )
            )

            delivery_time = (
                dispatch_time
                + pd.Timedelta(
                    days=int(rng.integers(1, 6))
                )
            )

            order_events.extend([
                ("payment_confirmed", payment_time),
                ("picking_started", picking_time),
                ("dispatched", dispatch_time),
                ("delivered", delivery_time),
            ])

            if order_status == "returned":

                return_time = (
                    delivery_time
                    + pd.Timedelta(
                        days=int(rng.integers(1, 15))
                    )
                )

                refund_time = (
                    return_time
                    + pd.Timedelta(
                        hours=int(rng.integers(1, 73))
                    )
                )

                order_events.extend([
                    ("return_requested", return_time),
                    ("refund_processed", refund_time),
                ])

        for activity, event_timestamp in order_events:

            events.append({
                "event_id": f"EVT{event_number:07d}",
                "order_id": order_id,
                "activity": activity,
                "event_timestamp": event_timestamp,
            })

            event_number += 1

    fulfilment_events = pd.DataFrame(events)

    fulfilment_events = fulfilment_events.sort_values(
        ["order_id", "event_timestamp"]
    ).reset_index(drop=True)

    return fulfilment_events


# ============================================================
# 10. GENERATE ALL SIX DATASETS
# ============================================================

def generate_synthetic_business_data(
    output_dir=None,
    seed=DEFAULT_SEED,
    order_count=DEFAULT_ORDER_COUNT,
    customer_count=DEFAULT_CUSTOMER_COUNT,
    overwrite=False,
):
    """
    Generate and save all six connected synthetic datasets.

    Parameters
    ----------
    output_dir : str or Path, optional
        Destination directory for the generated CSV files.
        Defaults to the project's data/raw directory.

    seed : int
        Random seed used for reproducibility.

    order_count : int
        Number of synthetic orders to generate.

    customer_count : int
        Number of synthetic customers to generate.

    overwrite : bool
        If False, existing target CSV files are protected.
        If True, existing target CSV files may be replaced.

    Returns
    -------
    dict
        Dictionary containing the six generated DataFrames.
    """

    # --------------------------------------------------------
    # Validate input parameters.
    # --------------------------------------------------------

    if not isinstance(seed, (int, np.integer)):
        raise TypeError("The random seed must be an integer.")

    if not isinstance(order_count, (int, np.integer)):
        raise TypeError("The order count must be an integer.")

    if not isinstance(customer_count, (int, np.integer)):
        raise TypeError("The customer count must be an integer.")

    if order_count <= 0 or customer_count <= 0:
        raise ValueError(
            "Order and customer counts must be positive."
        )

    if customer_count < 1:
        raise ValueError(
            "At least one customer is required."
        )

    if not isinstance(overwrite, bool):
        raise TypeError("overwrite must be True or False.")

    # --------------------------------------------------------
    # Resolve the output directory.
    # --------------------------------------------------------

    if output_dir is None:

        project_root = Path(__file__).resolve().parents[2]

        output_dir = (
            project_root / "data" / "raw"
        )

    else:
        output_dir = Path(output_dir)

    # --------------------------------------------------------
    # Protect existing generated files.
    # --------------------------------------------------------

    file_names = [
        "customers.csv",
        "products.csv",
        "orders.csv",
        "order_items.csv",
        "payments.csv",
        "fulfilment_events.csv",
    ]

    existing_files = [
        output_dir / file_name
        for file_name in file_names
        if (output_dir / file_name).exists()
    ]

    if existing_files and not overwrite:

        existing_names = [
            file.name for file in existing_files
        ]

        raise FileExistsError(
            "The following files already exist: "
            + ", ".join(existing_names)
            + ". Set overwrite=True only if replacement is intended."
        )

    # --------------------------------------------------------
    # Initialise the random number generator.
    # --------------------------------------------------------

    rng = np.random.default_rng(seed)

    # --------------------------------------------------------
    # Generate the connected datasets.
    # --------------------------------------------------------

    customers = generate_customers(
        rng,
        customer_count,
    )

    products = generate_products(
        rng,
    )

    orders = generate_orders(
        rng,
        customers,
        order_count,
    )

    order_items = generate_order_items(
        rng,
        orders,
        products,
    )

    payments = generate_payments(
        rng,
        orders,
        order_items,
    )

    fulfilment_events = generate_fulfilment_events(
        rng,
        orders,
    )

    datasets = {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": order_items,
        "payments": payments,
        "fulfilment_events": fulfilment_events,
    }

    # --------------------------------------------------------
    # Save the generated datasets.
    # --------------------------------------------------------

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    for name, dataframe in datasets.items():

        file_path = output_dir / f"{name}.csv"

        dataframe.to_csv(
            file_path,
            index=False,
            encoding="utf-8",
        )

    return datasets


# ============================================================
# 11. COMMAND-LINE EXECUTION
# ============================================================

if __name__ == "__main__":

    generated_datasets = generate_synthetic_business_data()

    print("=" * 65)
    print("SYNTHETIC BUSINESS DATA GENERATION")
    print("=" * 65)

    for dataset_name, dataframe in generated_datasets.items():

        print(
            f"{dataset_name}: "
            f"{len(dataframe):,} rows, "
            f"{len(dataframe.columns)} columns"
        )

    print("\nPASS: All six datasets were generated successfully.")
