#!/usr/bin/env python3
"""Test script to verify the FastAPI application structure."""

import sys

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        # Core modules
        from app.core.config import get_settings, Settings
        print("✓ app.core.config")
        
        from app.core.logging_config import setup_logging
        print("✓ app.core.logging_config")
        
        from app.core.middleware import ErrorHandlerMiddleware
        print("✓ app.core.middleware")
        
        # Models
        from app.models.requests import AnalyzeRequest, ExportRequest
        print("✓ app.models.requests")
        
        from app.models.responses import (
            AnalyzeResponse,
            StatusResponse,
            ExportResponse,
            ErrorResponse,
            ProgressMessage
        )
        print("✓ app.models.responses")
        
        # Services
        from app.services.analysis_service import AnalysisService
        print("✓ app.services.analysis_service")
        
        from app.services.export_service import ExportService
        print("✓ app.services.export_service")
        
        # API Routes
        from app.api.routes import analyze, status, export, websocket
        print("✓ app.api.routes.*")
        
        # Main app
        from app.main import create_app, app
        print("✓ app.main")
        
        print("\n✅ All imports successful!")
        return True
        
    except ImportError as e:
        print(f"\n❌ Import failed: {e}")
        return False


def test_settings():
    """Test settings configuration."""
    print("\nTesting settings...")
    
    try:
        from app.core.config import get_settings
        
        settings = get_settings()
        assert settings.app_name == "FastAPI Backend"
        assert settings.api_prefix == "/api"
        assert isinstance(settings.cors_origins, list)
        
        print("✓ Settings loaded correctly")
        print(f"  - App Name: {settings.app_name}")
        print(f"  - API Prefix: {settings.api_prefix}")
        print(f"  - Log Level: {settings.log_level}")
        
        print("\n✅ Settings test passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Settings test failed: {e}")
        return False


def test_app_creation():
    """Test that the FastAPI app can be created."""
    print("\nTesting app creation...")
    
    try:
        from app.main import create_app
        
        app = create_app()
        
        # Check that routes are registered
        routes = [route.path for route in app.routes]
        
        expected_routes = [
            "/",
            "/health",
            "/api/analyze",
            "/api/status/{session_id}",
            "/api/export/{session_id}",
            "/ws/progress/{session_id}",
        ]
        
        for expected in expected_routes:
            if expected in routes:
                print(f"✓ Route registered: {expected}")
            else:
                print(f"✗ Route missing: {expected}")
                return False
        
        print("\n✅ App creation test passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ App creation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("FastAPI Application Structure Test")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_settings,
        test_app_creation,
    ]
    
    results = []
    for test in tests:
        results.append(test())
        print()
    
    print("=" * 60)
    if all(results):
        print("✅ All tests passed!")
        return 0
    else:
        print("❌ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
