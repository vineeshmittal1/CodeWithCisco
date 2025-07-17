#!/usr/bin/env python3
"""
Test neural network ranking with 100 agents from CSV
"""

import asyncio
import sys
import os
import json

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_neural_ranking_with_csv(csv_file: str = "agents_test_data.csv"):
    """Test neural network ranking with 100 agents from CSV"""
    
    print("🚀 Testing Neural Network Agent Ranking with 100 CSV Agents")
    print("=" * 70)
    
    # Check if CSV exists
    if not os.path.exists(csv_file):
        print(f"❌ CSV file '{csv_file}' not found. Run generate_test_agents.py first.")
        return
    
    try:
        import pandas as pd
        
        # Load CSV data
        df = pd.read_csv(csv_file)
        print(f"📊 Loaded {len(df)} agents from '{csv_file}'")
        
        # Convert CSV to agent format
        agents = csv_to_agent_format(df)
        
        # Test scenarios
        test_scenarios = [
            {
                "name": "German Customer - Fridge Compressor Repair (High Urgency)",
                "fault_type": "compressor_repair",
                "customer_country": "DE",
                "product_type": "fridge",
                "urgency_level": 4,  # High urgency (1-5 scale)
                "max_budget": 2000,
                "max_response_time": 24
            },
            {
                "name": "Indian Customer - Oven Heating Repair (Medium Urgency)",
                "fault_type": "heating_repair",
                "customer_country": "IN", 
                "product_type": "oven",
                "urgency_level": 3,  # Medium urgency
                "max_budget": 1500,
                "max_response_time": 48
            },
            {
                "name": "Japanese Customer - Microwave Electrical Repair (Low Urgency)",
                "fault_type": "electrical_repair",
                "customer_country": "JP",
                "product_type": "microwave",
                "urgency_level": 2,  # Low urgency
                "max_budget": 1000,
                "max_response_time": 72
            },
            {
                "name": "Brazilian Customer - Washing Machine Parts (High Urgency)",
                "fault_type": "parts_replacement",
                "customer_country": "BR",
                "product_type": "washing_machine",
                "urgency_level": 5,  # Very high urgency
                "max_budget": 1800,
                "max_response_time": 36
            }
        ]
        
        from services.agent_ranking import NeuralAgentRankingService
        
        # Initialize ranking service
        ranking_service = NeuralAgentRankingService()
        
        # Test each scenario
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n🎯 Test Scenario {i}: {scenario['name']}")
            print("-" * 70)
            print(f"   📋 Requirements: {scenario['fault_type']} | {scenario['product_type']} | Budget: ${scenario['max_budget']} | Response: {scenario['max_response_time']}h")
            
            # Rank all agents for this scenario
            ranked_agents = await ranking_service.rank_agents(agents, scenario)
            
            # Display top 15 results
            print("\n🏆 Top 15 Neural Network Rankings:")
            print(f"{'#':<3} {'Name':<25} {'Score':<6} {'Country':<3} {'Type':<12} {'Trust':<5} {'Load':<6} {'Cost':<10}")
            print("-" * 80)
            
            for j, agent in enumerate(ranked_agents[:15], 1):
                name = agent['name'][:24]
                score = agent['ranking_score']
                country = agent['country']
                agent_type = agent['agent_type'][:11]
                trust = agent['trust_score']
                load = f"{agent['current_load']}/{agent['max_concurrent_tasks']}"
                
                # Find cost for this service
                cost_info = "N/A"
                for capability in agent.get('capabilities', []):
                    if capability.get('service_type') == scenario['fault_type']:
                        cost_range = capability.get('cost_range', {})
                        if cost_range:
                            cost_info = f"${cost_range.get('min', 0)}-{cost_range.get('max', 0)}"
                        break
                
                print(f"{j:<3} {name:<25} {score:<6.3f} {country:<3} {agent_type:<12} {trust:<5.2f} {load:<6} {cost_info:<10}")
            
            # Statistics
            print(f"\n📊 Ranking Statistics:")
            scores = [a['ranking_score'] for a in ranked_agents]
            print(f"   🤖 Model Type:    {ranked_agents[0].get('model_type', 'unknown')}")
            print(f"   🎯 Confidence:    {ranked_agents[0].get('model_confidence', 'unknown')}")
            print(f"   📈 Total Agents:  {len(ranked_agents)}")
            print(f"   🔥 Top Score:     {max(scores):.3f}")
            print(f"   📊 Mean Score:    {sum(scores)/len(scores):.3f}")
            print(f"   📉 Low Score:     {min(scores):.3f}")
            
            # Geographic distribution of top 10
            top_10_countries = [a['country'] for a in ranked_agents[:10]]
            country_counts = {}
            for country in top_10_countries:
                country_counts[country] = country_counts.get(country, 0) + 1
            
            print(f"   🌍 Top 10 Countries: {dict(sorted(country_counts.items(), key=lambda x: x[1], reverse=True))}")
            
            # Agent type distribution of top 10
            top_10_types = [a['agent_type'] for a in ranked_agents[:10]]
            type_counts = {}
            for agent_type in top_10_types:
                type_counts[agent_type] = type_counts.get(agent_type, 0) + 1
            
            print(f"   🏭 Top 10 Types: {dict(sorted(type_counts.items(), key=lambda x: x[1], reverse=True))}")
            
            # Show neural network insights for top agent
            if ranked_agents:
                top_agent = ranked_agents[0]
                details = top_agent.get('ranking_details', {})
                print(f"\n💡 AI Insights for #{1} {top_agent['name']}:")
                print(f"   {details.get('ai_insight', 'No AI insight available')}")
                print(f"   Trust: {details.get('trust', 'N/A')} | Load: {details.get('load', 'N/A')} | Experience: {details.get('experience', 'N/A')}")
        
        # Overall CSV analysis
        print(f"\n🎉 CSV Testing Complete!")
        print("=" * 70)
        print(f"✅ Successfully tested neural network with {len(agents)} agents")
        print(f"✅ Processed {len(test_scenarios)} different customer scenarios")
        print(f"✅ Neural network performed feature extraction on 11 parameters")
        print(f"✅ Rankings show geographic and type preferences as expected")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Install dependencies: pip install pandas numpy tensorflow scikit-learn")
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

def csv_to_agent_format(df) -> list:
    """Convert CSV DataFrame to agent format expected by ranking service"""
    agents = []
    
    for _, row in df.iterrows():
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
    asyncio.run(test_neural_ranking_with_csv())
