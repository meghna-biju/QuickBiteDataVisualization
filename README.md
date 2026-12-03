# QuickBite — Data & Backend Assignment

## Project Overview

This project analyses order data for QuickBite, a fictional food-delivery company operating across six Indian cities. It includes Python data-cleaning utilities, exploratory data analysis, visualizations, a REST API built using FastAPI, and a proposed AWS cloud architecture.

The objective is to transform raw order data into a reliable dataset, generate useful business insights, and expose the cleaned records through an API.

---

## Project Structure

```text
QuickBiteAssignment/
│
├── API building/
│   ├── main.py
│   └── requirements.txt
│
├── Data Analysis/
│   ├── analysis.py
│   ├── clean_data.py
│   ├── category_revenue.csv
│   ├── monthly_revenue.csv
│   ├── weekday_weekend.csv
│   └── outputs/
│       ├── category_revenue.png
│       └── monthly_revenue.png
│
├── Python/
│   ├── avg_order_value.py
│   └── clean_phone.py
│
├── Cloud Architecture/
│   └── Cloud_Architecture.png
├── bad_chart.png
├── orders_raw.csv
├── orders_clean.csv
└── README.md
```

---

# 1. Python

## 1.1 Average Order Value per Customer

The objective is to calculate the average order value for each customer.

### Problems identified in the original function

1. **Uninitialized dictionary key:** `totals[cust]` is accessed before the customer key is initialized, resulting in a `KeyError`.
2. **Incorrect denominator:** The function divides each customer's total by the total number of orders instead of that customer's number of valid orders.
3. **Missing values:** The function does not handle `None` amounts, resulting in a `TypeError`.
4. **Incorrect handling of customers without valid amounts:** Customers with no valid order amounts should not be assigned an artificial average.

### Corrected implementation

File: `Python/avg_order_value.py`

```python
def avg_order_value(orders):
    totals = {}
    counts = {}

    for order in orders:
        cust = order["customer"]
        amt = order["amount"]

        if amt is None:
            continue

        if cust not in totals:
            totals[cust] = 0
            counts[cust] = 0

        totals[cust] += amt
        counts[cust] += 1

    result = {}

    for cust in totals:
        result[cust] = totals[cust] / counts[cust]

    return result


orders = [
    {"customer": "A", "amount": 100},
    {"customer": "A", "amount": 50},
    {"customer": "B", "amount": None}
]

print(avg_order_value(orders))
```

**Output:**

```python
{'A': 75.0}
```

Customer B is excluded because there are no valid order amounts available for calculating an average.

## 1.2 Phone Number Cleaning

The objective is to normalize Indian phone numbers by removing spaces, dashes and leading Indian prefixes, returning a valid 10-digit number or `None`.

File: `Python/clean_phone.py`

```python
import re

def clean_phone(number):
    if number is None:
        return None

    number = str(number).strip()

    if number.upper() in ["N/A", "NA", "NONE", "NULL", ""]:
        return None

    number = re.sub(r"[\s()\-]", "", number)

    if number.startswith("+91"):
        number = number[3:]
    elif number.startswith("0"):
        number = number[1:]

    if re.fullmatch(r"[0-9]{10}", number) and number != "0000000000":
        return number

    return None


# Test cases
test_numbers = [
    "9876543210",
    "+91 98765-43210",
    "09876543210",
    "(+91) 7373373562",
    "12345",
    "N/A",
    None,
    "0000000000"
]

for number in test_numbers:
    print(number, "->", clean_phone(number))
```

**Test coverage:**

- Valid 10-digit number.
- Number with `+91` prefix.
- Number with leading zero.
- Number containing parentheses and separators.
- Invalid short number.
- Missing and placeholder values.
- All-zero invalid number.

---

# 2. API Building

A REST API was developed using **FastAPI** to access and manage the cleaned order dataset.

The API uses Pydantic for request validation and pandas for reading and updating CSV records.

### 2.1 Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks whether the API is running |
| GET | `/records` | Retrieves records with pagination and city filtering |
| POST | `/records` | Validates and adds a new order |

### GET `/health`

Returns:

```json
{
  "status": "ok"
}
```

### GET `/records`

Supports:
- `limit`: Maximum number of records returned.
- `offset`: Number of records to skip.
- `city`: Optional city-based filtering.

Example:

```text
http://127.0.0.1:8000/records?limit=10&offset=0&city=Mumbai
```

The response includes the total matching records, pagination details and the returned records.

### POST `/records`

Accepts a new order as JSON and validates fields using a Pydantic model.

Validation includes:
- Required order and customer details.
- Positive quantity and unit price.
- Discount between 0 and 100.
- Rating between 1 and 5.
- Valid order date.
- Valid order status.
- Duplicate order ID detection.

### 2.2 HTTP Status Codes

| Status Code | Meaning | Usage |
|---|---|---|
| 200 | OK | Successful health check and record retrieval |
| 201 | Created | New order successfully added |
| 409 | Conflict | Duplicate order ID |
| 422 | Unprocessable Entity | Invalid request data |
| 503 | Service Unavailable | Cleaned dataset unavailable |

### Why is pagination important?

Pagination limits the number of records returned in a single API response, reducing memory usage, response size and transfer time. It also makes data retrieval more efficient as the dataset grows.

### Which status codes were used and why?

HTTP 200 indicates successful requests, 201 confirms successful record creation, 409 identifies duplicate order IDs, 422 indicates invalid input, and 503 indicates that the cleaned dataset is unavailable.

### 2.3 Running the API

Navigate to the API folder:

```bash
cd "API building"
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the server:

```bash
python3 -m uvicorn main:app --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

The endpoints were tested through Swagger UI.

**Testing results:**

| Test | Expected Status | Result |
|---|---|---|
| GET `/health` | 200 | Passed |
| GET `/records` with city filter | 200 | Passed |
| POST valid order | 201 | Passed |
| POST duplicate order ID | 409 | Passed |
| POST invalid quantity | 422 | Passed |

---

# 3. Data Engineering and Analysis

## 3.1 Data Cleaning

The original dataset contained **8,175 records** and 16 columns.

The cleaning process involved removing duplicate records, correcting inconsistent formats, handling invalid values and standardizing categorical data.

The final cleaned dataset contains **7,974 records**.

### Data Quality Issues Identified

| Issue | Approximate Records Affected | Treatment |
|---|---:|---|
| Duplicate order IDs | 175 | Retained the first occurrence of each order ID |
| Exact duplicate rows | 150 (included within duplicate IDs) | Removed through duplicate handling |
| Invalid or out-of-period dates | 6 | Excluded records outside the 2025 reporting period |
| Invalid quantities | 20 | Removed records with zero or negative quantities |
| Missing phone numbers | 224 initially | Normalized phone numbers; invalid and missing values retained as null |
| Missing payment methods | 482 initially | Preserved missing values as null |
| Missing delivery times | 775 initially | Preserved missing values as null |
| Missing ratings | 1,155 initially | Preserved missing values as null |

The duplicate ID count and exact duplicate count overlap and should not be added together.

### Additional Data Cleaning Operations

**1. Date standardization**

- Parsed different date formats, including ISO, slash-separated and textual month formats.
- Excluded records outside the 2025 reporting period.

**2. City standardization**

- Standardized variations such as Bangalore/Bengaluru, Bombay/Mumbai, New Delhi/Delhi and Hyd/Hyderabad.
- Removed inconsistent casing and whitespace.

**3. Category and payment method standardization**

- Standardized capitalization and whitespace.
- Normalized payment method values.

**4. Order status standardization**

- Standardized order status values.
- Mapped variations such as `Canceled` to `Cancelled`.

**5. Phone number cleaning**

- Removed spaces, dashes and unnecessary punctuation.
- Removed Indian country and trunk prefixes.
- Invalid numbers were stored as missing values.

**6. Unit price cleaning**

- Removed currency symbols such as `₹` and `Rs.`.
- Converted values into numeric format.
- Invalid values were stored as missing.

**7. Discount and rating validation**

- Discounts outside the 0–100 range were treated as invalid.
- Ratings outside the 1–5 range were treated as invalid.

**8. Delivery time validation**

- Invalid or non-positive delivery times were treated as missing.

**9. Missing value treatment**

Missing values were not arbitrarily replaced with fabricated values. Unknown phone numbers, payment methods, delivery times and ratings were retained as null.

### Cleaning Results

| Metric | Value |
|---|---:|
| Original records | 8,175 |
| Final cleaned records | 7,974 |
| Records removed | 201 |
| Duplicate order IDs removed | 175 |
| Invalid dates removed | 6 |
| Invalid quantity records removed | 20 |

The cleaned dataset is saved as:

`orders_clean.csv`

The cleaning implementation is available in:

`Data Analysis/clean_data.py`

To run the data workflow from the repository root:

```bash
pip install pandas numpy matplotlib
python3 "Data Analysis/clean_data.py"
python3 "Data Analysis/analysis.py"
```

The analysis script saves summary CSV files in `Data Analysis/` and chart images in `Data Analysis/outputs/`.

## 3.2 Data Analysis

The cleaned dataset was used to perform three analyses.

Revenue calculations consider **delivered orders only**, since cancelled orders do not represent completed sales.

### Analysis 1: Top 5 Categories by Revenue

| Category | Delivered Revenue |
|---|---:|
| Biryani & Rice | ₹9,10,375.33 |
| Pizza | ₹8,44,891.35 |
| Burgers | ₹3,15,901.67 |
| Healthy Bowls | ₹2,96,077.80 |
| Desserts | ₹1,58,205.62 |

**Observation:**

Biryani & Rice and Pizza are the leading revenue-generating categories. Together, they contribute approximately 63.3% of total delivered revenue.

### Analysis 2: Month-over-Month Revenue Trend

| Month | Delivered Revenue |
|---|---:|
| January | ₹2,44,610.88 |
| February | ₹2,08,393.35 |
| March | ₹2,34,440.65 |
| April | ₹2,30,510.75 |
| May | ₹2,37,101.25 |
| June | ₹2,23,996.70 |
| July | ₹2,17,965.25 |
| August | ₹2,24,519.77 |
| September | ₹2,20,219.12 |
| October | ₹2,76,804.15 |
| November | ₹2,42,529.65 |
| December | ₹2,10,203.50 |

**Observation:**

October recorded the highest monthly delivered revenue, with a 25.69% increase over September. February recorded the lowest monthly revenue.

### Analysis 3: Weekday vs Weekend Performance

Weekdays generated higher total revenue overall because there are more weekdays in a year. However, after normalizing for the number of calendar days, weekends performed better. The dataset covers 261 weekdays and 104 weekend days in 2025.

| Daily Metric | Weekdays | Weekends |
|---|---:|---:|
| Calendar days | 261 | 104 |
| Average orders per day | 19.03 | 23.82 |
| Average revenue per day | ₹7,126.77 | ₹8,761.60 |

Weekend revenue per calendar day was approximately 23% higher, and weekend order volume per day was approximately 25% higher. Average order values remained similar at ₹374.56 on weekdays and ₹367.87 on weekends.

---

## 3.3 Business Insights and Recommendations

### 1. High revenue concentration in Biryani & Rice and Pizza

Biryani & Rice generated ₹9,10,375.33, while Pizza generated ₹8,44,891.35. Together, these categories account for approximately 63.3% of delivered revenue.

**Recommendation:** QuickBite should prioritize inventory availability and restaurant partnerships in these categories while using targeted promotions to strengthen other categories.

### 2. Significant revenue fluctuation across months

October recorded the highest monthly revenue of ₹2,76,804.15, representing a 25.69% increase over September. February recorded the lowest revenue at ₹2,08,393.35.

**Recommendation:** Management should investigate the factors behind October's growth and introduce targeted campaigns during weaker months.

### 3. Differences in weekday and weekend ordering patterns

Weekdays generated ₹18,60,088.20 across 4,966 orders, compared with ₹9,11,206.82 across 2,477 weekend orders. The average order values were relatively similar at ₹374.56 and ₹367.87, respectively.

**Recommendation:** QuickBite should plan delivery capacity and targeted promotions around the higher average daily order volume on weekends, while maintaining weekday coverage for the larger total weekly order volume.

---

# 4. Data Visualisation

## 4.1 Charts

Two different chart types were generated using Matplotlib.

### Chart 1: Top 5 Categories by Revenue

**File:** `Data Analysis/outputs/category_revenue.png`

**Chart type:** Horizontal bar chart.

**Title:** Biryani & Rice and Pizza Lead QuickBite's Revenue

**Axes:**
- X-axis: Delivered Revenue (₹)
- Y-axis: Food Category

**Observation:**

Biryani & Rice and Pizza are the two highest-revenue categories, together contributing approximately 63.3% of delivered revenue.

### Chart 2: Monthly Revenue Trend

**File:** `Data Analysis/outputs/monthly_revenue.png`

**Chart type:** Line chart.

**Title:** October Records the Highest Monthly Revenue

**Axes:**
- X-axis: Month (2025)
- Y-axis: Delivered Revenue (₹)

**Observation:**

October recorded the highest delivered revenue at ₹2,76,804.15, increasing by approximately 25.69% compared with September.

## 4.2 Problems with the Provided `bad_chart.png`

### 1. Missing axis labels and unclear data representation

- **Problem:** Neither Y-axis is labelled. The chart also does not explain what the bars and green line represent. The legend labels, "Sales" and "Other", are vague.
- **Fix:** Add descriptive axis labels with units, such as Monthly Revenue (₹) and Customer Growth (%), if those are the actual metrics. Use meaningful legend names that explain both data series.

### 2. Misleading scales and dual Y-axes

- **Problem:** The left Y-axis starts at 9 instead of zero, exaggerating the apparent differences between the bars. The chart also uses two Y-axes with different scales, making the relationship between the two data series difficult to interpret.
- **Fix:** Start the bar chart's Y-axis at zero. Prefer separate charts for metrics with different units or scales. If a secondary axis is necessary, label it clearly.

### 3. Poor visual design and clutter

- **Problem:** Bright, inconsistent bar colours, diagonal patterns, thick gridlines, oversized text and large legend boxes make the chart difficult to read. The legends also overlap the plotted data.
- **Fix:** Use a consistent, restrained colour palette, lighter gridlines, smaller typography and a compact legend positioned outside the plotting area.

---

# 5. Cloud Architecture

## 5.1 Cloud Provider Selection

**Chosen Cloud Provider: Amazon Web Services (AWS)**

AWS was selected because it provides scalable and managed services for storage, scheduled data processing, API hosting, monitoring and security. Its pay-as-you-go pricing model makes it suitable for a small-to-medium business like QuickBite.

### Architecture Components

1. **Amazon S3:** Stores raw and cleaned CSV files.
2. **Amazon EventBridge:** Triggers the nightly data-cleaning workflow.
3. **AWS Lambda:** Executes the Python data-cleaning script and saves the processed dataset to S3.
4. **Amazon ECS with Fargate:** Hosts the FastAPI application without requiring manual virtual machine management.
5. **Application Load Balancer:** Distributes incoming API requests across application containers.
6. **Amazon CloudWatch:** Monitors application logs, errors and performance.
7. **AWS IAM:** Manages access permissions between AWS services.

The nightly pipeline processes the raw dataset and updates the cleaned dataset, while the FastAPI application serves user requests using the cleaned data.

**Architecture diagram:** `Cloud Architecture/Cloud_Architecture.png`

### 5.2 Conceptual Questions

**1. What is the difference between object storage, a database and a virtual machine?**

- **Object storage:** Stores files such as CSVs, images and documents. Example: Amazon S3.
- **Database:** Stores structured records and supports querying, updating and managing data. Example: Amazon RDS.
- **Virtual machine:** A virtual computer with its own operating system and resources that can run applications. Example: Amazon EC2.

**2. Traffic suddenly grows 20 times. What would you check first, and what can the cloud do to help?**

I would first check API response time, request volume, error rates, CPU and memory utilization, and database performance to identify the bottleneck. AWS can help through load balancing, horizontal scaling of ECS tasks, caching and database scaling to handle increased traffic.

**3. Name one way to keep costs low and one common security mistake with API keys.**

To reduce costs, use S3 lifecycle policies to move older files to cheaper storage and run scheduled processing only when required. A common security mistake is hard-coding API keys in source code or committing them to GitHub; secrets should instead be stored securely using AWS Secrets Manager.

---

# 6. Learning Ability and AI Usage

## 6.1 Which AI tools did you use, and for what? Describe one time the AI gave a wrong or weak answer, and how you noticed.

I primarily used ChatGPT as a learning and debugging assistant throughout the assignment. I used it to understand the requirements, review Python data-cleaning logic, troubleshoot FastAPI implementation, interpret analysis results and understand AWS architecture choices.

One important review point was the weekday-versus-weekend comparison. Looking only at total revenue makes weekdays appear stronger, but weekdays occur on more calendar days. I updated the analysis to count all 261 weekdays and 104 weekend days in 2025, including days with zero delivered orders, and compared revenue and order volume per calendar day. This changed the interpretation: weekends perform better on a per-day basis. It reinforced the need to validate analytical conclusions against the underlying denominator and business context.

## 6.2 What was the hardest part, and what was completely new to you? How did you learn it, and how long did it take?

The most challenging part was building the FastAPI application and connecting it to the cleaned dataset. Understanding pagination, filtering, request validation and appropriate HTTP status codes required learning concepts beyond basic Python programming.

FastAPI was relatively new to me, so I learned through documentation, examples and hands-on implementation. I built the endpoints incrementally and tested them using Swagger UI, including successful requests and error scenarios.

I also explored AWS cloud architecture and learned how services such as S3, Lambda, EventBridge and ECS can work together to automate data processing and host an API.

I spent approximately **4–5 hours** working through the assignment, learning unfamiliar concepts, implementing the solution and testing the results.

## 6.3 A colleague says your numbers don't match their Excel sheet. How would you investigate?

I would first verify that both analyses use the same source dataset and number of records. Then I would compare data-cleaning steps, duplicate handling, missing-value treatment, date filters, order-status filters and revenue calculations.

I would also manually check a small sample of records, compare aggregation formulas and investigate rounding or data-type differences. This would help identify exactly where the discrepancy originates.

## 6.4 What is one thing you would improve with two more days?

With two additional days, I would improve the API by integrating a database instead of directly reading and updating CSV files. I would also add automated unit tests for data cleaning and API validation, improve error handling and test the application with larger datasets and concurrent requests.

---

# Assumptions and Notes

- The first occurrence of a duplicate order ID was retained as a deterministic deduplication rule. This does not establish that the retained record is necessarily the correct one.
- Exact duplicate rows are included in the duplicate order ID count and are not counted separately. Conflicting records with the same ID should be reviewed or quarantined in a production workflow.
- Revenue calculations use delivered orders only.
- Weekday/weekend daily averages use all calendar days in 2025, not only days with delivered orders.
- Missing values are preserved as null unless a deterministic correction is possible.