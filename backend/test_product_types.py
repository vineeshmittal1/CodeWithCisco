#!/usr/bin/env python3
"""
Test product type filtering and repair service classification
"""

import sys
sys.path.append('.')
import asyncio
import pandas as pd
from services.agent_ranking import NeuralAgentRankingService
from routes.chatbot import classify_issue_type

def test_product_type_filtering():
    """Test filtering agents by product type from CSV"""
    print("🧪 Testing Product Type Filtering")
    print("=" * 50)
    
    # Load CSV
    df = pd.read_csv('agents_test_data.csv')
    print(f"📊 Total agents in CSV: {len(df)}")
    
    # Check if product_type column exists
    if 'product_type' in df.columns:
        print("❌ CSV does not have product_type column yet")
        print("   Available columns:", list(df.columns))
        return
    
    # Show service type distribution
    print("\n🔧 Service Type Distribution:")
    service_counts = df['service_type'].value_counts()
    for service, count in service_counts.items():
        print(f"   {service}: {count} agents")
    
    # Show country distribution
    print("\n🌍 Country Distribution:")
    country_counts = df['country'].value_counts()
    for country, count in country_counts.head(10).items():
        print(f"   {country}: {count} agents")

def test_issue_classification():
    """Test issue classification with repair type"""
    print("\n🎯 Testing Issue Classification")
    print("=" * 50)
    
    test_cases = [
        ("My fridge compressor is broken", "repair"),
        ("Need to replace washing machine parts", "parts"),
        ("Oven not heating properly", "repair"),
        ("Microwave making strange noises", "repair"),
        ("Diagnose what's wrong with my appliance", "diagnosis"),
        ("Warranty claim for damaged fridge", "warranty")
    ]
    
    for description, expected in test_cases:
        result = classify_issue_type(description)
        status = "✅" if result.value == expected else "❌"
        print(f"   {status} \"{description}\" → {result.value} (expected: {expected})")

async def test_consortium_with_product_type():
    """Test consortium ranking with product type"""
    print("\n🤝 Testing Consortium with Product Type")
    print("=" * 50)
    
    ranking_service = NeuralAgentRankingService()
    
    # Test different product types
    product_types = ["fridge", "oven", "microwave", "washing_machine"]
    
    for product_type in product_types:
        print(f"\n🔧 Testing {product_type.upper()} repair:")
        
        try:
            consortiums = await ranking_service.rank_agent_consortiums_from_csv(
                customer_country="DE",
                urgency_level="high", 
                product_type=product_type
            )
            
            if consortiums:
                top_consortium = consortiums[0]
                print(f"   ✅ Found {len(consortiums)} consortiums")
                print(f"   🏆 Top consortium score: {top_consortium.get('ranking_score', 0):.3f}")
                print(f"   🌍 Countries: {', '.join(top_consortium.get('countries', []))}")
                
                # Show sub-agents
                if 'sub_agents' in top_consortium:
                    sub_agents = top_consortium['sub_agents']
                    print(f"   👥 Sub-agents:")
                    for agent_type, agent in sub_agents.items():
                        print(f"      {agent_type.title()}: {agent.get('name', 'Unknown')} ({agent.get('country', 'Unknown')})")
            else:
                print(f"   ❌ No consortiums found for {product_type}")
                
        except Exception as e:
            print(f"   ❌ Error testing {product_type}: {e}")

def main():
    """Run all tests"""
    print("🚀 Testing Updated Repair System with Product Types")
    print("=" * 70)
    
    # Test 1: Product type filtering
    test_product_type_filtering()
    
    # Test 2: Issue classification
    test_issue_classification()
    
    # Test 3: Consortium with product type
    asyncio.run(test_consortium_with_product_type())
    
    print("\n✅ All tests completed!")

if __name__ == "__main__":
    main()
