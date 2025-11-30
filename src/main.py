"""FastAPI application for the Price Elasticity Service.

This service provides REST API endpoints for calculating price elasticity
of demand and generating pricing insights for e-commerce managers.
"""
from datetime import date
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.models import SalesRecord, SalesData, ElasticityResult, PricingInsight
from src.elasticity import (
    calculate_elasticity,
    calculate_optimal_price_range,
    calculate_revenue_at_price
)

app = FastAPI(
    title="Price Elasticity Service",
    description="""
    A case study prototype for implementing price elasticity calculations 
    in an e-commerce context. This service provides managers with data-driven 
    pricing insights based on historical sales data.
    
    ## Features
    - Calculate price elasticity from historical sales data
    - Generate pricing recommendations
    - Estimate revenue impact of price changes
    - Provide actionable insights for managers
    
    ## Price Elasticity
    Price elasticity measures how sensitive customer demand is to price changes.
    
    - **Elastic demand** (|E| > 1): Customers are price-sensitive
    - **Inelastic demand** (|E| < 1): Customers are less price-sensitive
    """,
    version="1.0.0",
    contact={
        "name": "ElastiCom Team",
    }
)


class ElasticityRequest(BaseModel):
    """Request body for elasticity calculation."""
    sales_data: SalesData = Field(..., description="Historical sales data")


class RevenueEstimateRequest(BaseModel):
    """Request body for revenue estimation."""
    current_quantity: int = Field(..., gt=0, description="Current quantity sold")
    current_price: float = Field(..., gt=0, description="Current price")
    new_price: float = Field(..., gt=0, description="Proposed new price")
    elasticity: float = Field(..., description="Price elasticity coefficient")


class PricingInsightRequest(BaseModel):
    """Request body for pricing insight."""
    sales_data: SalesData = Field(..., description="Historical sales data")
    current_price: float = Field(..., gt=0, description="Current product price")


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - service health check."""
    return {
        "service": "Price Elasticity Service",
        "status": "healthy",
        "version": "1.0.0",
        "description": "Price elasticity calculation service for e-commerce"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/v1/elasticity", response_model=ElasticityResult, tags=["Elasticity"])
async def calculate_price_elasticity(request: ElasticityRequest):
    """Calculate price elasticity from historical sales data.
    
    This endpoint takes historical sales records and calculates the price
    elasticity coefficient using log-log regression. It returns the elasticity
    value along with an interpretation and recommendation.
    
    **Usage:**
    1. Provide at least 2 sales records for a product
    2. Each record should include date, price, and quantity sold
    3. Ensure all prices and quantities are positive
    
    **Returns:**
    - Elasticity coefficient
    - Human-readable interpretation
    - Confidence score (R-squared)
    - Pricing recommendation
    """
    try:
        result = calculate_elasticity(request.sales_data.records)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation error: {str(e)}")


@app.post("/api/v1/elasticity/insight", response_model=PricingInsight, tags=["Elasticity"])
async def get_pricing_insight(request: PricingInsightRequest):
    """Get pricing insights based on elasticity analysis.
    
    This endpoint calculates elasticity and then generates actionable
    pricing insights including optimal price ranges and risk assessment.
    
    **Returns:**
    - Current and optimal price ranges
    - Expected revenue impact
    - Risk level assessment
    """
    try:
        elasticity_result = calculate_elasticity(request.sales_data.records)
        insight = calculate_optimal_price_range(
            request.sales_data.records,
            request.current_price,
            elasticity_result
        )
        return insight
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation error: {str(e)}")


@app.post("/api/v1/revenue/estimate", tags=["Revenue"])
async def estimate_revenue(request: RevenueEstimateRequest):
    """Estimate revenue at a new price point.
    
    Given the current sales data and a proposed new price, this endpoint
    estimates the expected quantity sold and total revenue using the
    price elasticity coefficient.
    
    **Usage:**
    1. First calculate elasticity using /api/v1/elasticity
    2. Use the returned elasticity value with this endpoint
    3. Experiment with different price points
    
    **Returns:**
    - Current vs. estimated quantities
    - Current vs. estimated revenues
    - Revenue change amount and percentage
    """
    try:
        result = calculate_revenue_at_price(
            request.current_quantity,
            request.current_price,
            request.new_price,
            request.elasticity
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation error: {str(e)}")


# Sample data endpoint for demonstration
@app.get("/api/v1/sample-data", tags=["Demo"])
async def get_sample_data():
    """Get sample sales data for demonstration purposes.
    
    Returns example sales data that can be used to test the elasticity
    calculation endpoints. This is useful for understanding the API
    without having your own data.
    """
    sample_records = [
        {"product_id": "PROD-001", "date": "2024-01-01", "price": 29.99, "quantity_sold": 150, "category": "Electronics"},
        {"product_id": "PROD-001", "date": "2024-02-01", "price": 24.99, "quantity_sold": 220, "category": "Electronics"},
        {"product_id": "PROD-001", "date": "2024-03-01", "price": 34.99, "quantity_sold": 95, "category": "Electronics"},
        {"product_id": "PROD-001", "date": "2024-04-01", "price": 27.99, "quantity_sold": 180, "category": "Electronics"},
        {"product_id": "PROD-001", "date": "2024-05-01", "price": 31.99, "quantity_sold": 120, "category": "Electronics"},
        {"product_id": "PROD-001", "date": "2024-06-01", "price": 22.99, "quantity_sold": 250, "category": "Electronics"},
    ]
    
    return {
        "description": "Sample sales data for elasticity calculation demo",
        "usage": "POST this data to /api/v1/elasticity",
        "sample_request": {
            "sales_data": {
                "records": sample_records
            }
        }
    }
