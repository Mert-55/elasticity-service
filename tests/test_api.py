"""API tests for the Price Elasticity Service."""
import pytest
from fastapi.testclient import TestClient
from src.main import app


@pytest.fixture
def client():
    """Create a test client for the API."""
    return TestClient(app)


@pytest.fixture
def sample_sales_data():
    """Sample sales data for testing."""
    return {
        "sales_data": {
            "records": [
                {"product_id": "PROD-001", "date": "2024-01-01", "price": 29.99, "quantity_sold": 150, "category": "Electronics"},
                {"product_id": "PROD-001", "date": "2024-02-01", "price": 24.99, "quantity_sold": 220, "category": "Electronics"},
                {"product_id": "PROD-001", "date": "2024-03-01", "price": 34.99, "quantity_sold": 95, "category": "Electronics"},
                {"product_id": "PROD-001", "date": "2024-04-01", "price": 27.99, "quantity_sold": 180, "category": "Electronics"},
            ]
        }
    }


class TestHealthEndpoints:
    """Tests for health check endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns service info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Price Elasticity Service"
        assert data["status"] == "healthy"
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestElasticityEndpoint:
    """Tests for the elasticity calculation endpoint."""
    
    def test_calculate_elasticity_success(self, client, sample_sales_data):
        """Test successful elasticity calculation."""
        response = client.post("/api/v1/elasticity", json=sample_sales_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "elasticity" in data
        assert "interpretation" in data
        assert "confidence" in data
        assert "recommendation" in data
        assert data["product_id"] == "PROD-001"
    
    def test_calculate_elasticity_minimum_data(self, client):
        """Test elasticity calculation with minimum required data."""
        minimal_data = {
            "sales_data": {
                "records": [
                    {"product_id": "PROD-002", "date": "2024-01-01", "price": 10.0, "quantity_sold": 100},
                    {"product_id": "PROD-002", "date": "2024-02-01", "price": 15.0, "quantity_sold": 70},
                ]
            }
        }
        
        response = client.post("/api/v1/elasticity", json=minimal_data)
        
        assert response.status_code == 200
        assert response.json()["sample_size"] == 2
    
    def test_calculate_elasticity_insufficient_data(self, client):
        """Test error when insufficient data provided."""
        insufficient_data = {
            "sales_data": {
                "records": [
                    {"product_id": "PROD-003", "date": "2024-01-01", "price": 10.0, "quantity_sold": 100},
                ]
            }
        }
        
        response = client.post("/api/v1/elasticity", json=insufficient_data)
        
        assert response.status_code == 422  # Validation error (min_length=2)
    
    def test_calculate_elasticity_invalid_price(self, client):
        """Test error when invalid price provided."""
        invalid_data = {
            "sales_data": {
                "records": [
                    {"product_id": "PROD-004", "date": "2024-01-01", "price": 0, "quantity_sold": 100},
                    {"product_id": "PROD-004", "date": "2024-02-01", "price": 15.0, "quantity_sold": 70},
                ]
            }
        }
        
        response = client.post("/api/v1/elasticity", json=invalid_data)
        
        assert response.status_code == 422  # Validation error (price must be > 0)


class TestPricingInsightEndpoint:
    """Tests for the pricing insight endpoint."""
    
    def test_get_pricing_insight(self, client, sample_sales_data):
        """Test getting pricing insight."""
        insight_request = {
            "sales_data": sample_sales_data["sales_data"],
            "current_price": 29.99
        }
        
        response = client.post("/api/v1/elasticity/insight", json=insight_request)
        
        assert response.status_code == 200
        data = response.json()
        assert "optimal_price_range" in data
        assert "revenue_impact" in data
        assert "risk_level" in data
        assert data["current_price"] == 29.99


class TestRevenueEstimateEndpoint:
    """Tests for the revenue estimation endpoint."""
    
    def test_estimate_revenue_success(self, client):
        """Test successful revenue estimation."""
        request_data = {
            "current_quantity": 100,
            "current_price": 10.0,
            "new_price": 12.0,
            "elasticity": -1.5
        }
        
        response = client.post("/api/v1/revenue/estimate", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["current_revenue"] == 1000.0
        assert data["new_price"] == 12.0
        assert "estimated_quantity" in data
        assert "estimated_revenue" in data
        assert "revenue_change" in data
    
    def test_estimate_revenue_invalid_price(self, client):
        """Test error when invalid price provided."""
        request_data = {
            "current_quantity": 100,
            "current_price": -5.0,
            "new_price": 12.0,
            "elasticity": -1.5
        }
        
        response = client.post("/api/v1/revenue/estimate", json=request_data)
        
        assert response.status_code == 422  # Validation error


class TestSampleDataEndpoint:
    """Tests for the sample data endpoint."""
    
    def test_get_sample_data(self, client):
        """Test getting sample data."""
        response = client.get("/api/v1/sample-data")
        
        assert response.status_code == 200
        data = response.json()
        assert "sample_request" in data
        assert "sales_data" in data["sample_request"]
        assert "records" in data["sample_request"]["sales_data"]
    
    def test_sample_data_can_be_used(self, client):
        """Test that sample data can be used for elasticity calculation."""
        # Get sample data
        sample_response = client.get("/api/v1/sample-data")
        sample_data = sample_response.json()["sample_request"]
        
        # Use it for elasticity calculation
        elasticity_response = client.post("/api/v1/elasticity", json=sample_data)
        
        assert elasticity_response.status_code == 200
        assert "elasticity" in elasticity_response.json()
