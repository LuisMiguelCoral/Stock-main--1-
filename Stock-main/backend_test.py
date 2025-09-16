#!/usr/bin/env python3
"""
Backend API Testing for Stock Management System
Tests all CRUD operations, sales, historical data, averages, and dashboard
"""

import requests
import json
import sys
from datetime import datetime
import time

# Get backend URL from environment
BACKEND_URL = "https://salesflow-25.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.created_products = []
        self.created_sales = []
        self.test_results = {
            "produtos_crud": {"passed": 0, "failed": 0, "errors": []},
            "vendas": {"passed": 0, "failed": 0, "errors": []},
            "historico": {"passed": 0, "failed": 0, "errors": []},
            "medias": {"passed": 0, "failed": 0, "errors": []},
            "dashboard": {"passed": 0, "failed": 0, "errors": []}
        }
    
    def log_result(self, category, test_name, success, error_msg=None):
        """Log test result"""
        if success:
            self.test_results[category]["passed"] += 1
            print(f"✅ {test_name}")
        else:
            self.test_results[category]["failed"] += 1
            self.test_results[category]["errors"].append(f"{test_name}: {error_msg}")
            print(f"❌ {test_name}: {error_msg}")
    
    def test_connection(self):
        """Test basic connection to backend"""
        print("\n🔗 Testing Backend Connection...")
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                print("✅ Backend connection successful")
                return True
            else:
                print(f"❌ Backend connection failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Backend connection error: {str(e)}")
            return False
    
    def test_produtos_crud(self):
        """Test complete CRUD operations for products"""
        print("\n📦 Testing Produtos CRUD API...")
        
        # Test data - realistic products for inventory system
        test_products = [
            {"nome": "Notebook Dell Inspiron", "preco": 2500.00, "categoria": "Eletrônicos"},
            {"nome": "Mouse Logitech MX", "preco": 150.00, "categoria": "Periféricos"},
            {"nome": "Teclado Mecânico RGB", "preco": 300.00, "categoria": "Periféricos"},
            {"nome": "Monitor 24 polegadas", "preco": 800.00, "categoria": "Eletrônicos"},
            {"nome": "Cadeira Ergonômica", "preco": 450.00, "categoria": "Móveis"}
        ]
        
        # 1. CREATE - Test product creation
        for product_data in test_products:
            try:
                response = requests.post(f"{self.base_url}/produtos", json=product_data, timeout=10)
                if response.status_code == 200:
                    product = response.json()
                    self.created_products.append(product)
                    self.log_result("produtos_crud", f"Create product: {product_data['nome']}", True)
                    
                    # Verify required fields
                    required_fields = ["id", "nome", "preco", "categoria", "data_criacao"]
                    for field in required_fields:
                        if field not in product:
                            self.log_result("produtos_crud", f"Product missing field: {field}", False, f"Missing {field}")
                else:
                    self.log_result("produtos_crud", f"Create product: {product_data['nome']}", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("produtos_crud", f"Create product: {product_data['nome']}", False, str(e))
        
        if not self.created_products:
            print("❌ No products created, skipping remaining CRUD tests")
            return
        
        # 2. READ - Test listing all products
        try:
            response = requests.get(f"{self.base_url}/produtos", timeout=10)
            if response.status_code == 200:
                products = response.json()
                if len(products) >= len(self.created_products):
                    self.log_result("produtos_crud", "List all products", True)
                else:
                    self.log_result("produtos_crud", "List all products", False, f"Expected {len(self.created_products)}, got {len(products)}")
            else:
                self.log_result("produtos_crud", "List all products", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("produtos_crud", "List all products", False, str(e))
        
        # 3. READ - Test getting specific product
        if self.created_products:
            test_product = self.created_products[0]
            try:
                response = requests.get(f"{self.base_url}/produtos/{test_product['id']}", timeout=10)
                if response.status_code == 200:
                    product = response.json()
                    if product["id"] == test_product["id"]:
                        self.log_result("produtos_crud", "Get specific product", True)
                    else:
                        self.log_result("produtos_crud", "Get specific product", False, "ID mismatch")
                else:
                    self.log_result("produtos_crud", "Get specific product", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("produtos_crud", "Get specific product", False, str(e))
        
        # 4. UPDATE - Test product update
        if self.created_products:
            test_product = self.created_products[0]
            update_data = {"nome": "Notebook Dell Inspiron UPDATED", "preco": 2600.00}
            try:
                response = requests.put(f"{self.base_url}/produtos/{test_product['id']}", json=update_data, timeout=10)
                if response.status_code == 200:
                    updated_product = response.json()
                    if updated_product["nome"] == update_data["nome"] and updated_product["preco"] == update_data["preco"]:
                        self.log_result("produtos_crud", "Update product", True)
                        # Update our local copy
                        self.created_products[0] = updated_product
                    else:
                        self.log_result("produtos_crud", "Update product", False, "Update not reflected")
                else:
                    self.log_result("produtos_crud", "Update product", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("produtos_crud", "Update product", False, str(e))
        
        # 5. DELETE - Test product deletion (delete last product to keep others for sales tests)
        if len(self.created_products) > 1:
            test_product = self.created_products[-1]
            try:
                response = requests.delete(f"{self.base_url}/produtos/{test_product['id']}", timeout=10)
                if response.status_code == 200:
                    self.log_result("produtos_crud", "Delete product", True)
                    self.created_products.pop()  # Remove from our list
                else:
                    self.log_result("produtos_crud", "Delete product", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("produtos_crud", "Delete product", False, str(e))
    
    def test_vendas_api(self):
        """Test sales API"""
        print("\n💰 Testing Vendas API...")
        
        if not self.created_products:
            self.log_result("vendas", "Sales test", False, "No products available for sales")
            return
        
        # Create realistic sales data
        sales_data = [
            {"produto_id": self.created_products[0]["id"], "quantidade": 2},
            {"produto_id": self.created_products[1]["id"], "quantidade": 5},
            {"produto_id": self.created_products[0]["id"], "quantidade": 1},
            {"produto_id": self.created_products[2]["id"], "quantidade": 3}
        ]
        
        # 1. CREATE SALES - Test sales creation
        for sale_data in sales_data:
            try:
                response = requests.post(f"{self.base_url}/vendas", json=sale_data, timeout=10)
                if response.status_code == 200:
                    sale = response.json()
                    self.created_sales.append(sale)
                    
                    # Verify sale data
                    required_fields = ["id", "produto_id", "produto_nome", "quantidade", "valor_total", "data_venda"]
                    all_fields_present = all(field in sale for field in required_fields)
                    
                    if all_fields_present:
                        # Verify calculation
                        product = next(p for p in self.created_products if p["id"] == sale_data["produto_id"])
                        expected_total = product["preco"] * sale_data["quantidade"]
                        if abs(sale["valor_total"] - expected_total) < 0.01:  # Allow for floating point precision
                            self.log_result("vendas", f"Create sale for {sale['produto_nome']}", True)
                        else:
                            self.log_result("vendas", f"Create sale for {sale['produto_nome']}", False, f"Calculation error: expected {expected_total}, got {sale['valor_total']}")
                    else:
                        missing_fields = [field for field in required_fields if field not in sale]
                        self.log_result("vendas", f"Create sale", False, f"Missing fields: {missing_fields}")
                else:
                    self.log_result("vendas", "Create sale", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("vendas", "Create sale", False, str(e))
        
        # 2. LIST SALES - Test listing all sales
        try:
            response = requests.get(f"{self.base_url}/vendas", timeout=10)
            if response.status_code == 200:
                sales = response.json()
                if len(sales) >= len(self.created_sales):
                    self.log_result("vendas", "List all sales", True)
                else:
                    self.log_result("vendas", "List all sales", False, f"Expected {len(self.created_sales)}, got {len(sales)}")
            else:
                self.log_result("vendas", "List all sales", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("vendas", "List all sales", False, str(e))
    
    def test_historico_api(self):
        """Test historical data API"""
        print("\n📊 Testing Histórico API...")
        
        try:
            response = requests.get(f"{self.base_url}/historico", timeout=10)
            if response.status_code == 200:
                historico = response.json()
                
                if isinstance(historico, list):
                    self.log_result("historico", "Get historical data", True)
                    
                    # Verify structure of historical data
                    if historico:
                        first_entry = historico[0]
                        required_fields = ["mes", "ano", "produtos", "total_produtos"]
                        if all(field in first_entry for field in required_fields):
                            self.log_result("historico", "Historical data structure", True)
                            
                            # Verify that total_produtos matches actual count
                            if first_entry["total_produtos"] == len(first_entry["produtos"]):
                                self.log_result("historico", "Historical data count accuracy", True)
                            else:
                                self.log_result("historico", "Historical data count accuracy", False, "Count mismatch")
                        else:
                            missing_fields = [field for field in required_fields if field not in first_entry]
                            self.log_result("historico", "Historical data structure", False, f"Missing fields: {missing_fields}")
                    else:
                        self.log_result("historico", "Historical data content", False, "Empty historical data")
                else:
                    self.log_result("historico", "Get historical data", False, "Response is not a list")
            else:
                self.log_result("historico", "Get historical data", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("historico", "Get historical data", False, str(e))
    
    def test_medias_api(self):
        """Test sales averages API"""
        print("\n📈 Testing Médias API...")
        
        try:
            response = requests.get(f"{self.base_url}/medias", timeout=10)
            if response.status_code == 200:
                medias = response.json()
                
                if isinstance(medias, list):
                    self.log_result("medias", "Get sales averages", True)
                    
                    if medias:
                        first_entry = medias[0]
                        required_fields = ["produto_id", "produto_nome", "categoria", "total_vendas", "total_valor", "media_mensal", "media_por_venda"]
                        if all(field in first_entry for field in required_fields):
                            self.log_result("medias", "Averages data structure", True)
                            
                            # Verify calculation logic
                            if first_entry["total_vendas"] > 0:
                                expected_avg_per_sale = first_entry["total_valor"] / first_entry["total_vendas"]
                                if abs(first_entry["media_por_venda"] - expected_avg_per_sale) < 0.01:
                                    self.log_result("medias", "Average per sale calculation", True)
                                else:
                                    self.log_result("medias", "Average per sale calculation", False, "Calculation error")
                            else:
                                self.log_result("medias", "Average calculation", False, "No sales data")
                        else:
                            missing_fields = [field for field in required_fields if field not in first_entry]
                            self.log_result("medias", "Averages data structure", False, f"Missing fields: {missing_fields}")
                    else:
                        # This is acceptable if no sales exist
                        self.log_result("medias", "Averages data content", True)
                else:
                    self.log_result("medias", "Get sales averages", False, "Response is not a list")
            else:
                self.log_result("medias", "Get sales averages", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("medias", "Get sales averages", False, str(e))
    
    def test_dashboard_api(self):
        """Test dashboard statistics API"""
        print("\n🎯 Testing Dashboard API...")
        
        try:
            response = requests.get(f"{self.base_url}/dashboard", timeout=10)
            if response.status_code == 200:
                dashboard = response.json()
                
                required_fields = ["total_produtos", "total_vendas", "valor_total_vendas", "categorias"]
                if all(field in dashboard for field in required_fields):
                    self.log_result("dashboard", "Dashboard data structure", True)
                    
                    # Verify data types
                    if (isinstance(dashboard["total_produtos"], int) and 
                        isinstance(dashboard["total_vendas"], int) and 
                        isinstance(dashboard["valor_total_vendas"], (int, float)) and
                        isinstance(dashboard["categorias"], dict)):
                        self.log_result("dashboard", "Dashboard data types", True)
                        
                        # Verify logical consistency
                        if dashboard["total_produtos"] >= 0 and dashboard["total_vendas"] >= 0:
                            self.log_result("dashboard", "Dashboard data consistency", True)
                        else:
                            self.log_result("dashboard", "Dashboard data consistency", False, "Negative values")
                    else:
                        self.log_result("dashboard", "Dashboard data types", False, "Incorrect data types")
                else:
                    missing_fields = [field for field in required_fields if field not in dashboard]
                    self.log_result("dashboard", "Dashboard data structure", False, f"Missing fields: {missing_fields}")
            else:
                self.log_result("dashboard", "Get dashboard data", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("dashboard", "Get dashboard data", False, str(e))
    
    def test_error_scenarios(self):
        """Test error handling scenarios"""
        print("\n⚠️  Testing Error Scenarios...")
        
        # Test getting non-existent product
        try:
            response = requests.get(f"{self.base_url}/produtos/non-existent-id", timeout=10)
            if response.status_code == 404:
                self.log_result("produtos_crud", "Get non-existent product (404)", True)
            else:
                self.log_result("produtos_crud", "Get non-existent product (404)", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_result("produtos_crud", "Get non-existent product (404)", False, str(e))
        
        # Test creating sale for non-existent product
        try:
            response = requests.post(f"{self.base_url}/vendas", json={"produto_id": "non-existent-id", "quantidade": 1}, timeout=10)
            if response.status_code == 404:
                self.log_result("vendas", "Create sale for non-existent product (404)", True)
            else:
                self.log_result("vendas", "Create sale for non-existent product (404)", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_result("vendas", "Create sale for non-existent product (404)", False, str(e))
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("🧪 BACKEND TEST SUMMARY")
        print("="*60)
        
        total_passed = 0
        total_failed = 0
        
        for category, results in self.test_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total_passed += passed
            total_failed += failed
            
            status = "✅ PASS" if failed == 0 else "❌ FAIL"
            print(f"{category.upper()}: {status} ({passed} passed, {failed} failed)")
            
            if results["errors"]:
                for error in results["errors"]:
                    print(f"  ❌ {error}")
        
        print("-" * 60)
        print(f"TOTAL: {total_passed} passed, {total_failed} failed")
        
        if total_failed == 0:
            print("🎉 ALL TESTS PASSED!")
            return True
        else:
            print(f"⚠️  {total_failed} TESTS FAILED")
            return False

def main():
    """Main test execution"""
    print("🚀 Starting Backend API Tests for Stock Management System")
    print(f"Backend URL: {BACKEND_URL}")
    
    tester = BackendTester()
    
    # Test connection first
    if not tester.test_connection():
        print("❌ Cannot connect to backend. Exiting.")
        sys.exit(1)
    
    # Run all tests
    tester.test_produtos_crud()
    tester.test_vendas_api()
    tester.test_historico_api()
    tester.test_medias_api()
    tester.test_dashboard_api()
    tester.test_error_scenarios()
    
    # Print summary
    success = tester.print_summary()
    
    return 0 if success else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)