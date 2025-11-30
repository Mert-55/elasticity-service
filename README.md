# Price Elasticity Service

A case study prototype for implementing price elasticity calculations in an e-commerce context. This service provides managers with data-driven pricing insights based on historical sales data.

## Overview

Price elasticity of demand measures how sensitive customer demand is to price changes. This service calculates elasticity coefficients and provides actionable pricing recommendations.

### Key Features

- **Elasticity Calculation**: Calculate price elasticity using log-log regression
- **Pricing Insights**: Get optimal price range recommendations
- **Revenue Estimation**: Estimate revenue impact of price changes
- **RESTful API**: Easy integration with existing systems

## Price Elasticity Explained

The price elasticity formula is:

```
Elasticity = (% Change in Quantity Demanded) / (% Change in Price)
```

**Interpretation:**
- |E| > 1: **Elastic demand** - customers are price-sensitive, price decreases may increase revenue
- |E| < 1: **Inelastic demand** - customers are less price-sensitive, price increases may increase revenue
- |E| = 1: **Unit elastic** - proportional changes in price and quantity

## Installation

### Prerequisites

- Python 3.10+
- pip

### Setup

1. Clone the repository:
```bash
git clone https://github.com/Mert-55/elasticity-service.git
cd elasticity-service
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the service:
```bash
PYTHONPATH=. uvicorn src.main:app --host 0.0.0.0 --port 8000
```

4. Access the API documentation at: http://localhost:8000/docs

## API Endpoints

### Health Check

```bash
GET /
GET /health
```

### Calculate Elasticity

```bash
POST /api/v1/elasticity
```

**Request Body:**
```json
{
  "sales_data": {
    "records": [
      {"product_id": "PROD-001", "date": "2024-01-01", "price": 29.99, "quantity_sold": 150},
      {"product_id": "PROD-001", "date": "2024-02-01", "price": 24.99, "quantity_sold": 220}
    ]
  }
}
```

**Response:**
```json
{
  "product_id": "PROD-001",
  "elasticity": -2.5273,
  "interpretation": "Demand is highly elastic...",
  "confidence": 0.9846,
  "sample_size": 4,
  "price_range": [24.99, 34.99],
  "recommendation": "High elasticity suggests customers are very price-sensitive..."
}
```

### Get Pricing Insights

```bash
POST /api/v1/elasticity/insight
```

### Estimate Revenue

```bash
POST /api/v1/revenue/estimate
```

**Request Body:**
```json
{
  "current_quantity": 150,
  "current_price": 29.99,
  "new_price": 24.99,
  "elasticity": -2.5273
}
```

### Sample Data

```bash
GET /api/v1/sample-data
```

Returns sample sales data for testing the API.

## Running Tests

```bash
PYTHONPATH=. pytest tests/ -v
```

## Project Structure

```
elasticity-service/
├── src/
│   ├── __init__.py
│   ├── main.py         # FastAPI application
│   ├── models.py       # Pydantic data models
│   └── elasticity.py   # Core calculation logic
├── tests/
│   ├── __init__.py
│   ├── test_api.py     # API integration tests
│   └── test_elasticity.py  # Unit tests
├── requirements.txt
├── .gitignore
└── README.md
```

## Use Cases

### For E-commerce Managers

1. **Price Optimization**: Determine whether to increase or decrease prices based on demand elasticity
2. **Promotional Planning**: Identify products where discounts will drive significant volume increases
3. **Revenue Forecasting**: Estimate revenue impact before implementing price changes
4. **Competitive Strategy**: Understand how price-sensitive your market is

### Example Workflow

1. Collect historical sales data with varying prices
2. Submit data to `/api/v1/elasticity` to calculate elasticity
3. Review the interpretation and recommendation
4. Use `/api/v1/revenue/estimate` to model different price scenarios
5. Make data-driven pricing decisions

## License

This is a case study prototype for educational and demonstration purposes.
