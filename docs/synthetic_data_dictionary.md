# Synthetic Business Dataset: Data Dictionary

## 1. Purpose

This document defines the structure, relationships and business
rules for the synthetic business dataset used by the Business
Intelligence and Predictive Analytics Platform.

The dataset is designed to support six analytical areas:

1. Sales analytics
2. Customer analytics
3. Financial analytics
4. Fraud and anomaly detection
5. Operational analytics
6. Predictive analytics and forecasting

All records will be synthetically generated. They will not
represent actual customers, businesses or financial transactions.

## 2. Dataset Generation Parameters

| Parameter | Specification |
|---|---|
| Number of orders | 5,000 |
| Number of customers | 1,000 |
| Number of products | 30 |
| Product categories | 5 |
| Geographic regions | 8 to 10 UK regions |
| Historical period | January 2023 to December 2025 |
| Number of monthly periods | 36 |
| Data format | CSV |
| Reproducibility | Fixed random seed |

The number of order items and fulfilment events will depend on
the generated order activity.

## 3. Dataset Structure

### 3.1 Customers

File: `customers.csv`

Purpose: Stores the synthetic customer records.

| Field | Description |
|---|---|
| customer_id | Unique customer identifier |
| registration_date | Date the customer registered |
| region | Customer's assigned UK region |

Primary key: `customer_id`

### 3.2 Products

File: `products.csv`

Purpose: Stores the synthetic product catalogue.

| Field | Description |
|---|---|
| product_id | Unique product identifier |
| product_name | Product name |
| category | Product category |
| unit_cost | Business cost of one product unit |
| list_price | Standard selling price per unit |

Primary key: `product_id`

### 3.3 Orders

File: `orders.csv`

Purpose: Stores the main order records.

| Field | Description |
|---|---|
| order_id | Unique order identifier |
| customer_id | Customer who placed the order |
| order_date | Date the order was placed |
| region | Region associated with the order |
| sales_channel | Channel through which the order was placed |
| order_status | Final order status |

Primary key: `order_id`

Foreign keys:
- `customer_id` references `customers.customer_id`

Possible order statuses:
- delivered
- returned
- cancelled

### 3.4 Order Items

File: `order_items.csv`

Purpose: Stores the individual products included in each order.

An order can contain multiple order items.

| Field | Description |
|---|---|
| order_item_id | Unique order item identifier |
| order_id | Associated order identifier |
| product_id | Purchased product identifier |
| quantity | Number of units purchased |
| unit_price | Selling price per unit before discount |
| unit_cost | Business cost per unit |
| discount_rate | Discount applied as a decimal |
| line_revenue | Revenue after discount |
| line_cost | Total product cost |
| gross_profit | Revenue minus product cost |

Primary key: `order_item_id`

Foreign keys:
- `order_id` references `orders.order_id`
- `product_id` references `products.product_id`

Financial calculation rules:

`line_revenue = quantity * unit_price * (1 - discount_rate)`

`line_cost = quantity * unit_cost`

`gross_profit = line_revenue - line_cost`

These calculations exclude additional overheads, tax and other
operating expenses. Gross profit must therefore not be interpreted
as net profit.

### 3.5 Payments

File: `payments.csv`

Purpose: Stores the payment transaction associated with each order.

| Field | Description |
|---|---|
| transaction_id | Unique payment transaction identifier |
| order_id | Associated order identifier |
| transaction_date | Date the payment was processed |
| payment_method | Method used for payment |
| payment_status | Final payment status |
| transaction_amount | Amount associated with the transaction |
| failed_attempts | Number of unsuccessful payment attempts |
| billing_shipping_mismatch | Synthetic risk indicator |
| unusual_location | Synthetic risk indicator |
| fraud_label | Synthetic fraud-risk classification |

Primary key: `transaction_id`

Foreign key:
- `order_id` references `orders.order_id`

The initial design uses one final payment record per order.

Possible payment statuses:
- paid
- refunded
- failed

The fraud label will be generated using documented synthetic
rules. It will not represent confirmed real-world fraud.

### 3.6 Fulfilment Events

File: `fulfilment_events.csv`

Purpose: Records the operational events associated with orders.

Each order can have multiple fulfilment events.

| Field | Description |
|---|---|
| event_id | Unique event identifier |
| order_id | Associated order identifier |
| activity | Operational activity |
| event_timestamp | Date and time the activity occurred |

Primary key: `event_id`

Foreign key:
- `order_id` references `orders.order_id`

Example activities:
- order_placed
- payment_confirmed
- payment_failed
- picking_started
- dispatched
- delivered
- return_requested
- refund_processed
- order_cancelled

Event timestamps must follow a logically valid sequence.

## 4. Relationships Between Datasets

The expected relationships are:

- One customer can place multiple orders.
- Each order belongs to one customer.
- Each order contains one or more order items.
- Each order item references one product.
- One product can appear in multiple order items.
- Each order has one final payment record.
- Each order can generate multiple fulfilment events.

All foreign keys must reference existing records.

## 5. Data Quality and Business Rules

The generator and subsequent validation procedures must verify:

1. Primary identifiers are present and unique.
2. Foreign keys reference existing records.
3. Order dates fall within the defined historical period.
4. Customer registration dates do not occur after their order dates.
5. Quantities are positive whole numbers.
6. Unit prices and unit costs are non-negative.
7. Discount rates are between zero and one.
8. Revenue, cost and gross profit calculations are consistent.
9. Payment amounts reconcile with the associated order totals.
10. Payment statuses are compatible with order statuses.
11. Fulfilment event timestamps follow the expected sequence.
12. Generated fraud labels follow documented synthetic rules.

## 6. Analytical Limitations

The datasets are designed to demonstrate analytical methods and
software engineering practices.

They are not genuine commercial records or evidence of actual
customer behaviour.

Synthetic fraud labels and customer activity classifications
must be interpreted in the context of their generation rules.

Model performance on these datasets cannot establish how well
a model would perform on genuine business data.

The dataset is intended for reproducible portfolio development,
testing and demonstration.

## 7. Reproducibility

The datasets will be generated using a reusable Python module
stored in:

`src/data/generate_synthetic_business_data.py`

A fixed random seed will allow the same dataset to be regenerated
consistently.

Generated raw and processed CSV files will be stored locally
under the project's data directories and excluded from GitHub
through the repository's `.gitignore` rules.
