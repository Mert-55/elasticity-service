"""Core price elasticity calculation module.

This module provides functions to calculate price elasticity of demand
using historical sales data. Price elasticity measures how sensitive
the quantity demanded is to a change in price.

Formula: Elasticity = (% Change in Quantity) / (% Change in Price)

Interpretation:
- |E| > 1: Elastic demand (sensitive to price changes)
- |E| < 1: Inelastic demand (insensitive to price changes)
- |E| = 1: Unit elastic demand
"""
import numpy as np
from scipy import stats
from src.models import SalesRecord, ElasticityResult, PricingInsight


def calculate_elasticity(records: list[SalesRecord]) -> ElasticityResult:
    """Calculate price elasticity from sales records.
    
    Uses log-log regression to estimate the price elasticity coefficient.
    The regression equation is: ln(Q) = α + E * ln(P)
    where E is the price elasticity coefficient.
    
    Args:
        records: List of sales records for a single product
        
    Returns:
        ElasticityResult with calculated elasticity and interpretation
        
    Raises:
        ValueError: If insufficient data or invalid prices/quantities
    """
    if len(records) < 2:
        raise ValueError("At least 2 data points required for elasticity calculation")
    
    product_id = records[0].product_id
    
    # Extract prices and quantities
    prices = np.array([r.price for r in records])
    quantities = np.array([r.quantity_sold for r in records])
    
    # Validate data
    if np.any(prices <= 0):
        raise ValueError("All prices must be positive")
    if np.any(quantities <= 0):
        raise ValueError("All quantities must be positive for log transformation")
    
    # Calculate log values for log-log regression
    log_prices = np.log(prices)
    log_quantities = np.log(quantities)
    
    # Perform linear regression
    slope, intercept, r_value, p_value, std_err = stats.linregress(log_prices, log_quantities)
    
    # The slope is the price elasticity coefficient
    elasticity = slope
    r_squared = r_value ** 2
    
    # Generate interpretation
    interpretation = _interpret_elasticity(elasticity)
    recommendation = _generate_recommendation(elasticity, r_squared)
    
    return ElasticityResult(
        product_id=product_id,
        elasticity=round(elasticity, 4),
        interpretation=interpretation,
        confidence=round(r_squared, 4),
        sample_size=len(records),
        price_range=(float(min(prices)), float(max(prices))),
        recommendation=recommendation
    )


def _interpret_elasticity(elasticity: float) -> str:
    """Generate human-readable interpretation of elasticity coefficient."""
    abs_e = abs(elasticity)
    
    if abs_e > 1.5:
        sensitivity = "highly elastic (very sensitive to price changes)"
    elif abs_e > 1:
        sensitivity = "elastic (sensitive to price changes)"
    elif abs_e > 0.5:
        sensitivity = "moderately inelastic (somewhat insensitive to price changes)"
    else:
        sensitivity = "highly inelastic (insensitive to price changes)"
    
    direction = "decreases" if elasticity < 0 else "increases"
    
    return (
        f"Demand is {sensitivity}. "
        f"A 1% increase in price leads to approximately {abs(elasticity):.2f}% "
        f"{direction} in quantity demanded."
    )


def _generate_recommendation(elasticity: float, confidence: float) -> str:
    """Generate pricing recommendation based on elasticity."""
    abs_e = abs(elasticity)
    
    if confidence < 0.3:
        return (
            "Low confidence in elasticity estimate. "
            "Consider gathering more data before making pricing decisions."
        )
    
    if abs_e > 1.5:
        return (
            "High elasticity suggests customers are very price-sensitive. "
            "Consider competitive pricing and promotional discounts. "
            "Price reductions may increase total revenue."
        )
    elif abs_e > 1:
        return (
            "Elastic demand indicates moderate price sensitivity. "
            "Small price adjustments could significantly impact demand. "
            "Monitor competitor pricing closely."
        )
    elif abs_e > 0.5:
        return (
            "Moderately inelastic demand suggests some pricing power. "
            "Moderate price increases may be feasible without major demand loss."
        )
    else:
        return (
            "Highly inelastic demand indicates strong pricing power. "
            "Consider price increases to maximize revenue, "
            "but monitor customer satisfaction and competitive alternatives."
        )


def calculate_optimal_price_range(
    records: list[SalesRecord],
    current_price: float,
    elasticity_result: ElasticityResult
) -> PricingInsight:
    """Calculate optimal pricing insights based on elasticity.
    
    Args:
        records: Historical sales records
        current_price: Current product price
        elasticity_result: Previously calculated elasticity result
        
    Returns:
        PricingInsight with recommendations for managers
    """
    elasticity = elasticity_result.elasticity
    abs_e = abs(elasticity)
    confidence = elasticity_result.confidence
    
    # Calculate optimal price range based on elasticity
    if abs_e > 1:
        # Elastic: recommend lower price range
        lower_bound = current_price * 0.90
        upper_bound = current_price * 1.05
        risk_level = "Medium" if confidence > 0.5 else "High"
        revenue_impact = "Price reduction may increase total revenue due to elastic demand"
    elif abs_e > 0.5:
        # Moderately inelastic
        lower_bound = current_price * 0.95
        upper_bound = current_price * 1.10
        risk_level = "Low" if confidence > 0.5 else "Medium"
        revenue_impact = "Moderate price flexibility with stable demand expected"
    else:
        # Highly inelastic
        lower_bound = current_price * 0.95
        upper_bound = current_price * 1.20
        risk_level = "Low" if confidence > 0.5 else "Medium"
        revenue_impact = "Price increases likely to increase revenue with minimal demand impact"
    
    return PricingInsight(
        product_id=elasticity_result.product_id,
        current_price=current_price,
        optimal_price_range=(round(lower_bound, 2), round(upper_bound, 2)),
        revenue_impact=revenue_impact,
        risk_level=risk_level
    )


def calculate_revenue_at_price(
    current_quantity: int,
    current_price: float,
    new_price: float,
    elasticity: float
) -> dict:
    """Estimate revenue at a new price point using elasticity.
    
    Args:
        current_quantity: Current quantity sold
        current_price: Current price
        new_price: Proposed new price
        elasticity: Price elasticity coefficient
        
    Returns:
        Dictionary with estimated quantity and revenue
    """
    if current_price <= 0 or new_price <= 0:
        raise ValueError("Prices must be positive")
    
    # Calculate price change percentage
    price_change_pct = (new_price - current_price) / current_price
    
    # Estimate quantity change using elasticity
    quantity_change_pct = elasticity * price_change_pct
    
    # Calculate new quantity
    new_quantity = current_quantity * (1 + quantity_change_pct)
    new_quantity = max(0, round(new_quantity))  # Ensure non-negative
    
    # Calculate revenues
    current_revenue = current_price * current_quantity
    new_revenue = new_price * new_quantity
    
    return {
        "current_price": current_price,
        "current_quantity": current_quantity,
        "current_revenue": round(current_revenue, 2),
        "new_price": new_price,
        "estimated_quantity": new_quantity,
        "estimated_revenue": round(new_revenue, 2),
        "revenue_change": round(new_revenue - current_revenue, 2),
        "revenue_change_pct": round((new_revenue - current_revenue) / current_revenue * 100, 2) if current_revenue > 0 else 0
    }
