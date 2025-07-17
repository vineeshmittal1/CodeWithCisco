#!/usr/bin/env python3
"""
Generate realistic CSV with 100 agents for testing neural network ranking
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

def generate_100_agents_csv():
    """Generate realistic CSV with 100 agents for testing neural network ranking"""
    
    np.random.seed(42)  # For reproducible results
    random.seed(42)
    
    # Define realistic data distributions
    countries = ["DE", "IN", "JP", "BR", "US", "IT", "FR", "KR", "CN", "GB", "NL", "ES", "AU", "CA", "SG"]
    agent_types = ["manufacturer", "vendor", "repair", "logistics", "third_party"]
    service_types = ["repair", "heating_repair", "electrical_repair", "parts_replacement", "diagnostic"]
    compliance_zones = {
        "DE": "gdpr", "IT": "gdpr", "FR": "gdpr", "NL": "gdpr", "ES": "gdpr", "GB": "gdpr",
        "IN": "pdpb", "SG": "pdpb", "JP": "gdpr", "KR": "gdpr", "CN": "pipl",
        "BR": "lgpd", "US": "ccpa", "CA": "pipeda", "AU": "privacy_act"
    }
    
    # Company name templates by country
    company_templates = {
        "DE": ["TechFix", "Reparatur", "Siemens", "Bosch", "Deutsche", "Berlin", "Munich"],
        "IN": ["TechCare", "RepairWala", "Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad"],
        "JP": ["Mitsubishi", "Panasonic", "Sony", "Tokyo", "Osaka", "Kyoto", "Yokohama"],
        "BR": ["Conserto", "Reparo", "Sao Paulo", "Rio", "Brasilia", "Belo", "Salvador"],
        "US": ["FixIt", "Repair", "Tech", "Service", "Pro", "Expert", "Quick"],
        "IT": ["Riparazione", "Servizio", "Milano", "Roma", "Firenze", "Venezia", "Napoli"],
        "FR": ["Réparation", "Service", "Paris", "Lyon", "Marseille", "Toulouse", "Nice"],
        "KR": ["Samsung", "LG", "Seoul", "Busan", "Incheon", "Daegu", "Daejeon"],
        "CN": ["Haier", "Midea", "Beijing", "Shanghai", "Guangzhou", "Shenzhen", "Chengdu"],
        "GB": ["British", "London", "Manchester", "Birmingham", "Leeds", "Glasgow"],
        "NL": ["Amsterdam", "Rotterdam", "Utrecht", "Eindhoven", "Groningen"],
        "ES": ["Madrid", "Barcelona", "Valencia", "Sevilla", "Bilbao"],
        "AU": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide"],
        "CA": ["Toronto", "Vancouver", "Montreal", "Calgary", "Ottawa"],
        "SG": ["Singapore", "Asia", "Pacific", "Southeast", "Regional"]
    }
    
    agents = []
    
    for i in range(100):
        # Select country and corresponding data
        country = random.choice(countries)
        agent_type = random.choice(agent_types)
        service_type = random.choice(service_types)
        compliance_zone = compliance_zones.get(country, "gdpr")
        
        # Generate company name
        template = random.choice(company_templates.get(country, ["Global", "International"]))
        suffix = random.choice(["Tech", "Services", "Solutions", "Repair", "Group", "Ltd", "Corp"])
        company_name = f"{template} {suffix}"
        
        # Generate realistic trust scores (higher for developed countries)
        if country in ["DE", "JP", "US", "GB", "FR", "IT", "NL", "CA", "AU"]:
            trust_base = 0.75
        elif country in ["KR", "SG", "ES"]:
            trust_base = 0.70
        else:
            trust_base = 0.65
        
        trust_score = np.clip(np.random.normal(trust_base, 0.15), 0.3, 1.0)
        
        # Generate performance metrics based on agent type
        if agent_type == "manufacturer":
            # Manufacturers: high trust, higher costs, longer response, high success
            current_load = random.randint(2, 7)
            max_tasks = random.randint(5, 12)
            total_tasks = random.randint(200, 1200)
            response_time = random.randint(18000, 86400)  # 5-24 hours
            success_rate = np.clip(np.random.normal(0.88, 0.08), 0.7, 0.98)
            cost_min = random.randint(800, 1500)
            cost_max = cost_min + random.randint(500, 1500)
            
        elif agent_type == "vendor":
            # Vendors: good trust, medium costs, medium response, very high success
            current_load = random.randint(1, 5)
            max_tasks = random.randint(4, 8)
            total_tasks = random.randint(150, 800)
            response_time = random.randint(14400, 72000)  # 4-20 hours
            success_rate = np.clip(np.random.normal(0.92, 0.06), 0.8, 0.99)
            cost_min = random.randint(400, 1000)
            cost_max = cost_min + random.randint(300, 800)
            
        elif agent_type == "repair":
            # Repair: medium trust, low costs, fast response, medium success
            current_load = random.randint(0, 4)
            max_tasks = random.randint(6, 15)
            total_tasks = random.randint(50, 600)
            response_time = random.randint(7200, 43200)  # 2-12 hours
            success_rate = np.clip(np.random.normal(0.78, 0.12), 0.6, 0.95)
            cost_min = random.randint(200, 600)
            cost_max = cost_min + random.randint(200, 600)
            
        elif agent_type == "logistics":
            # Logistics: good trust, low costs, variable response, high success
            current_load = random.randint(3, 8)
            max_tasks = random.randint(8, 20)
            total_tasks = random.randint(100, 400)
            response_time = random.randint(21600, 172800)  # 6-48 hours
            success_rate = np.clip(np.random.normal(0.85, 0.10), 0.7, 0.98)
            cost_min = random.randint(100, 400)
            cost_max = cost_min + random.randint(100, 500)
            
        else:  # third_party
            # Third party: variable trust, variable costs, fast response, variable success
            current_load = random.randint(0, 6)
            max_tasks = random.randint(3, 10)
            total_tasks = random.randint(20, 300)
            response_time = random.randint(3600, 36000)  # 1-10 hours
            success_rate = np.clip(np.random.normal(0.70, 0.18), 0.4, 0.92)
            cost_min = random.randint(150, 800)
            cost_max = cost_min + random.randint(150, 700)
        
        agent = {
            "id": f"agent_{i+1:03d}",
            "name": company_name,
            "agent_type": agent_type,
            "country": country,
            "trust_score": round(trust_score, 3),
            "current_load": current_load,
            "max_concurrent_tasks": max_tasks,
            "total_tasks_completed": total_tasks,
            "average_response_time": response_time,
            "compliance_zone": compliance_zone,
            "service_type": service_type,
            "success_rate": round(success_rate, 3),
            "cost_min": cost_min,
            "cost_max": cost_max,
            "created_at": (datetime.now() - timedelta(days=random.randint(30, 730))).isoformat()
        }
        
        agents.append(agent)
    
    # Create DataFrame and save to CSV
    df = pd.DataFrame(agents)
    
    # Sort by country then by agent type for better organization
    df = df.sort_values(['country', 'agent_type', 'trust_score'], ascending=[True, True, False])
    
    # Reset index to have clean sequential IDs
    df.reset_index(drop=True, inplace=True)
    df['id'] = [f"agent_{i+1:03d}" for i in range(len(df))]
    
    # Save to CSV
    csv_filename = "agents_test_data.csv"
    df.to_csv(csv_filename, index=False)
    
    print(f"✅ Generated {len(df)} agents and saved to '{csv_filename}'")
    
    # Print summary statistics
    print("\n📊 Agent Distribution Summary:")
    print("=" * 50)
    print("By Country:")
    print(df['country'].value_counts().to_string())
    
    print("\nBy Agent Type:")
    print(df['agent_type'].value_counts().to_string())
    
    print("\nBy Service Type:")
    print(df['service_type'].value_counts().to_string())
    
    print(f"\nTrust Score Statistics:")
    print(f"Mean: {df['trust_score'].mean():.3f}")
    print(f"Min:  {df['trust_score'].min():.3f}")
    print(f"Max:  {df['trust_score'].max():.3f}")
    
    print(f"\nSuccess Rate Statistics:")
    print(f"Mean: {df['success_rate'].mean():.3f}")
    print(f"Min:  {df['success_rate'].min():.3f}")
    print(f"Max:  {df['success_rate'].max():.3f}")
    
    print(f"\nCost Range:")
    print(f"Min Cost: ${df['cost_min'].min()}")
    print(f"Max Cost: ${df['cost_max'].max()}")
    
    # Show first few rows
    print(f"\n📋 Sample Data (First 5 Rows):")
    print(df.head().to_string())
    
    return csv_filename

if __name__ == "__main__":
    generate_100_agents_csv()
