"""Data models for the price elasticity service."""
import datetime
from typing import Optional
from pydantic import BaseModel, Field


class SalesRecord(BaseModel):
    """Represents a single sales data point."""
    product_id: str = Field(..., description="Unique identifier for the product")
    date: datetime.date = Field(..., description="Date of the sales record")
    price: float = Field(..., gt=0, description="Unit price of the product")
    quantity_sold: int = Field(..., ge=0, description="Number of units sold")
    category: Optional[str] = Field(None, description="Product category")


class SalesData(BaseModel):
    """Collection of sales records for analysis."""
    records: list[SalesRecord] = Field(..., min_length=2, description="List of sales records")


class ElasticityResult(BaseModel):
    """Result of price elasticity calculation."""
    product_id: str = Field(..., description="Product identifier")
    elasticity: float = Field(..., description="Price elasticity coefficient")
    interpretation: str = Field(..., description="Human-readable interpretation")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score (R-squared)")
    sample_size: int = Field(..., description="Number of data points used")
    price_range: tuple[float, float] = Field(..., description="Min and max prices in the data")
    recommendation: str = Field(..., description="Pricing recommendation for managers")


class PricingInsight(BaseModel):
    """Pricing insight for managers."""
    product_id: str = Field(..., description="Product identifier")
    current_price: float = Field(..., description="Current product price")
    optimal_price_range: tuple[float, float] = Field(..., description="Recommended price range")
    revenue_impact: str = Field(..., description="Expected revenue impact description")
    risk_level: str = Field(..., description="Risk level of price change")
