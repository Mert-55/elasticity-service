"""Unit tests for the price elasticity calculation module."""
import pytest
from datetime import date
from src.models import SalesRecord
from src.elasticity import (
    calculate_elasticity,
    calculate_optimal_price_range,
    calculate_revenue_at_price,
    _interpret_elasticity,
    _generate_recommendation
)


def create_sample_record(product_id: str, price: float, quantity: int, record_date: str = "2024-01-01") -> SalesRecord:
    """Helper function to create sample sales records."""
    return SalesRecord(
        product_id=product_id,
        date=date.fromisoformat(record_date),
        price=price,
        quantity_sold=quantity,
        category="Test"
    )


class TestCalculateElasticity:
    """Tests for the calculate_elasticity function."""
    
    def test_elastic_demand(self):
        """Test calculation with elastic demand data (|E| > 1)."""
        # Data with strong negative correlation between price and quantity
        records = [
            create_sample_record("PROD-001", 10.0, 200, "2024-01-01"),
            create_sample_record("PROD-001", 15.0, 80, "2024-02-01"),
            create_sample_record("PROD-001", 20.0, 50, "2024-03-01"),
            create_sample_record("PROD-001", 12.0, 150, "2024-04-01"),
        ]
        
        result = calculate_elasticity(records)
        
        assert result.product_id == "PROD-001"
        assert result.elasticity < -1  # Elastic demand (negative)
        assert result.sample_size == 4
        assert result.confidence >= 0 and result.confidence <= 1
        assert "elastic" in result.interpretation.lower()
    
    def test_inelastic_demand(self):
        """Test calculation with inelastic demand data (|E| < 1)."""
        # Data with weak correlation between price and quantity
        records = [
            create_sample_record("PROD-002", 10.0, 100, "2024-01-01"),
            create_sample_record("PROD-002", 12.0, 95, "2024-02-01"),
            create_sample_record("PROD-002", 14.0, 92, "2024-03-01"),
            create_sample_record("PROD-002", 11.0, 98, "2024-04-01"),
        ]
        
        result = calculate_elasticity(records)
        
        assert result.product_id == "PROD-002"
        assert abs(result.elasticity) < 1  # Inelastic demand
        assert result.sample_size == 4
    
    def test_minimum_records(self):
        """Test that calculation works with minimum 2 records."""
        records = [
            create_sample_record("PROD-003", 10.0, 100, "2024-01-01"),
            create_sample_record("PROD-003", 15.0, 70, "2024-02-01"),
        ]
        
        result = calculate_elasticity(records)
        
        assert result.product_id == "PROD-003"
        assert result.sample_size == 2
    
    def test_insufficient_records_raises_error(self):
        """Test that fewer than 2 records raises ValueError."""
        records = [
            create_sample_record("PROD-004", 10.0, 100, "2024-01-01"),
        ]
        
        with pytest.raises(ValueError, match="At least 2 data points required"):
            calculate_elasticity(records)
    
    def test_zero_quantity_raises_error(self):
        """Test that zero quantities raise ValueError (log undefined)."""
        records = [
            create_sample_record("PROD-005", 10.0, 100, "2024-01-01"),
            create_sample_record("PROD-005", 15.0, 0, "2024-02-01"),
        ]
        
        with pytest.raises(ValueError, match="positive"):
            calculate_elasticity(records)
    
    def test_price_range_calculation(self):
        """Test that price range is correctly calculated."""
        records = [
            create_sample_record("PROD-006", 10.0, 100, "2024-01-01"),
            create_sample_record("PROD-006", 25.0, 50, "2024-02-01"),
            create_sample_record("PROD-006", 15.0, 80, "2024-03-01"),
        ]
        
        result = calculate_elasticity(records)
        
        assert result.price_range == (10.0, 25.0)


class TestInterpretElasticity:
    """Tests for elasticity interpretation."""
    
    def test_highly_elastic_interpretation(self):
        """Test interpretation for highly elastic demand."""
        interpretation = _interpret_elasticity(-2.0)
        assert "highly elastic" in interpretation.lower()
        assert "2.00%" in interpretation
    
    def test_elastic_interpretation(self):
        """Test interpretation for elastic demand."""
        interpretation = _interpret_elasticity(-1.2)
        assert "elastic" in interpretation.lower()
    
    def test_inelastic_interpretation(self):
        """Test interpretation for moderately inelastic demand."""
        interpretation = _interpret_elasticity(-0.7)
        assert "inelastic" in interpretation.lower()
    
    def test_highly_inelastic_interpretation(self):
        """Test interpretation for highly inelastic demand."""
        interpretation = _interpret_elasticity(-0.3)
        assert "highly inelastic" in interpretation.lower()


class TestGenerateRecommendation:
    """Tests for recommendation generation."""
    
    def test_low_confidence_recommendation(self):
        """Test recommendation when confidence is low."""
        recommendation = _generate_recommendation(-1.5, 0.2)
        assert "low confidence" in recommendation.lower()
    
    def test_high_elasticity_recommendation(self):
        """Test recommendation for high elasticity."""
        recommendation = _generate_recommendation(-2.0, 0.8)
        assert "price-sensitive" in recommendation.lower()
    
    def test_inelastic_recommendation(self):
        """Test recommendation for inelastic demand."""
        recommendation = _generate_recommendation(-0.3, 0.7)
        assert "pricing power" in recommendation.lower()


class TestCalculateOptimalPriceRange:
    """Tests for optimal price range calculation."""
    
    def test_elastic_demand_price_range(self):
        """Test price range recommendation for elastic demand."""
        records = [
            create_sample_record("PROD-007", 10.0, 200, "2024-01-01"),
            create_sample_record("PROD-007", 15.0, 80, "2024-02-01"),
        ]
        
        elasticity_result = calculate_elasticity(records)
        insight = calculate_optimal_price_range(records, 12.0, elasticity_result)
        
        assert insight.product_id == "PROD-007"
        assert insight.current_price == 12.0
        # For elastic demand, should recommend lower prices
        assert insight.optimal_price_range[0] < insight.current_price


class TestCalculateRevenueAtPrice:
    """Tests for revenue estimation."""
    
    def test_price_increase_with_elastic_demand(self):
        """Test revenue estimation when increasing price with elastic demand."""
        result = calculate_revenue_at_price(
            current_quantity=100,
            current_price=10.0,
            new_price=15.0,  # 50% increase
            elasticity=-2.0  # Elastic
        )
        
        assert result["current_revenue"] == 1000.0
        assert result["new_price"] == 15.0
        # With elastic demand, quantity should drop significantly
        assert result["estimated_quantity"] < 100
    
    def test_price_decrease_with_elastic_demand(self):
        """Test revenue estimation when decreasing price with elastic demand."""
        result = calculate_revenue_at_price(
            current_quantity=100,
            current_price=10.0,
            new_price=8.0,  # 20% decrease
            elasticity=-2.0  # Elastic
        )
        
        # With elastic demand, quantity should increase with price decrease
        assert result["estimated_quantity"] > 100
    
    def test_price_increase_with_inelastic_demand(self):
        """Test revenue estimation when increasing price with inelastic demand."""
        result = calculate_revenue_at_price(
            current_quantity=100,
            current_price=10.0,
            new_price=12.0,  # 20% increase
            elasticity=-0.5  # Inelastic
        )
        
        # With inelastic demand, quantity drop should be smaller
        assert result["estimated_quantity"] >= 90
        # Revenue should likely increase with inelastic demand
        assert result["estimated_revenue"] >= result["current_revenue"]
    
    def test_invalid_price_raises_error(self):
        """Test that invalid prices raise ValueError."""
        with pytest.raises(ValueError, match="positive"):
            calculate_revenue_at_price(100, 0, 10.0, -1.0)
        
        with pytest.raises(ValueError, match="positive"):
            calculate_revenue_at_price(100, 10.0, -5.0, -1.0)
    
    def test_quantity_never_negative(self):
        """Test that estimated quantity is never negative."""
        result = calculate_revenue_at_price(
            current_quantity=100,
            current_price=10.0,
            new_price=50.0,  # Huge increase
            elasticity=-5.0  # Very elastic
        )
        
        assert result["estimated_quantity"] >= 0
