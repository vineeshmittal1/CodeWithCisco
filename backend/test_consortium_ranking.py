#!/usr/bin/env python3
"""
Test consortium-based ranking - groups of 4 different agent types
"""

import asyncio
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_consortium_ranking():
    """Test neural network consortium ranking with 4-agent groups"""
    
    print("🤝 Testing Consortium-Based Agent Ranking (4-Agent Groups)")
    print("=" * 70)
    
    try:
        from services.agent_ranking import NeuralAgentRankingService
        
        # Initialize ranking service
        ranking_service = NeuralAgentRankingService()
        
        # Load agents from CSV
        if os.path.exists("agents_test_data.csv"):
            agents = load_agents_from_csv("agents_test_data.csv")
            print(f"📊 Loaded {len(agents)} agents from CSV")
        else:
            print("❌ agents_test_data.csv not found. Run generate_test_agents.py first.")
            return
        
        # Test scenario
        requirements = {
            "fault_type": "compressor_repair",
            "customer_country": "DE",
            "product_type": "fridge",
            "urgency_level": 4,  # High urgency
            "max_budget": 2000,
            "max_response_time": 24
        }
        
        print(f"\n🎯 Test Scenario: German Customer - Fridge Compressor Repair")
        print("-" * 70)
        print(f"   Service: {requirements['fault_type']}")
        print(f"   Product: {requirements['product_type']}")
        print(f"   Budget: ${requirements['max_budget']}")
        print(f"   Max Response: {requirements['max_response_time']}h")
        print(f"   Urgency: {requirements['urgency_level']}/5")
        
        # Test consortium-based ranking
        print("\n🤝 Creating 4-Agent Consortiums...")
        consortium_rankings = await ranking_service.rank_agent_consortiums(agents, requirements)
        
        if not consortium_rankings:
            print("❌ No consortiums could be created. Need agents of all 4 types.")
            return
        
        print(f"✅ Created {len(consortium_rankings)} consortiums")
        
        # Display top 10 consortium rankings
        print("\n🏆 Top 10 Consortium Rankings:")
        print(f"{'#':<2} {'Consortium Name':<30} {'Score':<6} {'Trust':<5} {'Countries':<20} {'Load':<8}")
        print("-" * 80)
        
        for i, consortium in enumerate(consortium_rankings[:10], 1):
            name = consortium['name'][:29]
            score = consortium['ranking_score']
            trust = consortium['trust_score']
            countries = ', '.join(consortium.get('geographic_coverage', []))[:19]
            total_load = consortium['current_load']
            max_load = consortium['max_concurrent_tasks']
            load_str = f"{total_load}/{max_load}"
            
            print(f"{i:<2} {name:<30} {score:<6.3f} {trust:<5.2f} {countries:<20} {load_str:<8}")
        
        # Show detailed breakdown of top consortium
        if consortium_rankings:
            top_consortium = consortium_rankings[0]
            print(f"\n🔍 Detailed Breakdown of #{1}: {top_consortium['name']}")
            print("-" * 70)
            
            sub_agents = top_consortium.get('sub_agents', {})
            for agent_type, agent in sub_agents.items():
                print(f"   {agent_type.upper():12}: {agent['name'][:25]:25} ({agent['country']}) - Trust: {agent['trust_score']:.2f}")
            
            # Show ranking details
            details = top_consortium.get('ranking_details', {})
            print(f"\n🤖 AI Analysis:")
            print(f"   {details.get('ai_insight', 'No AI insight available')}")
            print(f"   Model Type: {details.get('model', 'unknown')}")
            print(f"   Confidence: {details.get('confidence', 'unknown')}")
            print(f"   {details.get('consortium_structure', '')}")
            print(f"   {details.get('geographic_coverage', '')}")
            print(f"   {details.get('cost', 'Cost info not available')}")
        
        # Statistics
        scores = [c['ranking_score'] for c in consortium_rankings]
        print(f"\n📊 Consortium Ranking Statistics:")
        print(f"   Total Consortiums: {len(consortium_rankings)}")
        print(f"   Mean Score:        {sum(scores)/len(scores):.3f}")
        print(f"   Highest Score:     {max(scores):.3f}")
        print(f"   Lowest Score:      {min(scores):.3f}")
        print(f"   Model Type:        {consortium_rankings[0].get('model_type', 'unknown')}")
        
        # Geographic diversity analysis
        print(f"\n🌍 Geographic Diversity Analysis:")
        country_combinations = {}
        for consortium in consortium_rankings:
            countries = tuple(sorted(consortium.get('geographic_coverage', [])))
            country_combinations[countries] = country_combinations.get(countries, 0) + 1
        
        print("   Most Common Country Combinations:")
        for combo, count in sorted(country_combinations.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"     {', '.join(combo)}: {count} consortiums")
        
        print("\n✅ Consortium ranking test completed!")
        print("🎯 Each ranking now contains 4 different agent types working together!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def load_agents_from_csv(csv_file: str) -> list:
    """Load agents from CSV (same as before)"""
    import csv
    agents = []
    
    with open(csv_file, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            agent = {
                "_id": str(row['id']),
                "name": str(row['name']),
                "agent_type": str(row['agent_type']),
                "country": str(row['country']),
                "trust_score": float(row['trust_score']),
                "current_load": int(row['current_load']),
                "max_concurrent_tasks": int(row['max_concurrent_tasks']),
                "total_tasks_completed": int(row['total_tasks_completed']),
                "average_response_time": float(row['average_response_time']),
                "compliance_zones": [str(row['compliance_zone'])],
                "capabilities": [{
                    "service_type": str(row['service_type']),
                    "success_rate": float(row['success_rate']),
                    "cost_range": {
                        "min": float(row['cost_min']),
                        "max": float(row['cost_max'])
                    }
                }],
                "status": "active"
            }
            agents.append(agent)
    
    return agents

if __name__ == "__main__":
    asyncio.run(test_consortium_ranking())
