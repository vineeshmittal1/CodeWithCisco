from typing import List, Dict, Any
import math
import numpy as np
import tensorflow as tf
from tensorflow import keras
from sklearn.preprocessing import StandardScaler
import joblib
import os
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress TensorFlow warnings
tf.get_logger().setLevel('ERROR')

class NeuralAgentRankingService:
    def __init__(self):
        # Fallback weights for when neural network is not available
        self.weights = {
            "trust_score": 0.25,
            "cost_efficiency": 0.20,
            "response_time": 0.20,
            "success_rate": 0.15,
            "availability": 0.10,
            "compliance": 0.10
        }
        
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'trust_score', 'cost_efficiency', 'response_time', 
            'success_rate', 'availability', 'compliance',
            'total_tasks_completed', 'geographic_distance',
            'urgency_level', 'agent_type', 'product_type'
        ]
        
        self.model_path = "models/neural_agent_ranking.h5"
        self.scaler_path = "models/neural_scaler.pkl"
        
        # Initialize model
        self._load_or_create_model()
    
    def _load_or_create_model(self):
        """Load existing neural network model or create new one"""
        try:
            if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
                self.model = keras.models.load_model(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
                logger.info("✅ Neural network model loaded successfully")
            else:
                logger.info("🔄 Creating new neural network model with synthetic data...")
                self._create_and_train_model()
        except Exception as e:
            logger.error(f"❌ Neural network failed: {e}, using weighted scoring fallback")
            self.model = None
    def _build_neural_model(self, input_dim: int):
        """Build neural network architecture"""
        model = keras.Sequential([
            # Input layer
            keras.layers.Dense(128, activation='relu', input_shape=(input_dim,)),
            keras.layers.BatchNormalization(),
            keras.layers.Dropout(0.3),
            
            # Hidden layers
            keras.layers.Dense(64, activation='relu'),
            keras.layers.BatchNormalization(),
            keras.layers.Dropout(0.2),
            
            keras.layers.Dense(32, activation='relu'),
            keras.layers.Dropout(0.1),
            
            keras.layers.Dense(16, activation='relu'),
            
            # Output layer - customer satisfaction score (0-1)
            keras.layers.Dense(1, activation='sigmoid')
        ])
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae', 'mse']
        )
        
        return model
    
    def _generate_synthetic_training_data(self, n_samples: int = 2000):
        """Generate realistic synthetic training data for neural network"""
        np.random.seed(42)
        
        X, y = [], []
        
        for _ in range(n_samples):
            # Generate realistic agent features
            trust_score = np.random.beta(3, 2)  # Skewed towards higher trust
            cost_efficiency = np.random.beta(2, 2)  # Uniform-ish distribution
            response_time = np.random.beta(2, 3)  # Skewed towards faster response
            success_rate = np.random.beta(4, 1)  # Skewed towards higher success
            availability = np.random.beta(3, 2)  # Good availability generally
            compliance = np.random.choice([0.3, 0.8, 1.0], p=[0.2, 0.3, 0.5])  # Categorical
            
            # Additional features
            total_tasks = np.random.exponential(200)  # Experience level
            geographic_distance = np.random.uniform(0, 1)  # 0=same country, 1=far
            urgency_level = np.random.choice([0.2, 0.5, 0.8], p=[0.3, 0.4, 0.3])  # Low/Med/High
            agent_type = np.random.choice([1, 2, 3, 4])  # 1=Manufacturer, 2=CompressorVendor, 3=RepairFranchise, 4=Logistics
            product_type = np.random.choice([1, 2, 3, 4])  # 1=Fridge, 2=Oven, 3=Microwave, 4=WashingMachine
            
            features = [
                trust_score, cost_efficiency, response_time, success_rate,
                availability, compliance, min(total_tasks/1000, 1.0),
                geographic_distance, urgency_level, agent_type, product_type
            ]
            
            # Generate realistic satisfaction score with complex interactions
            base_satisfaction = (
                0.25 * trust_score +
                0.20 * cost_efficiency +
                0.15 * response_time +
                0.15 * success_rate +
                0.10 * availability +
                0.10 * compliance +
                0.05 * (1 - geographic_distance)
            )
            
            # Add non-linear interactions (what neural networks are good at!)
            # High trust + high speed = bonus satisfaction
            trust_speed_bonus = 0.1 * (trust_score * response_time) ** 2
            
            # Cost-quality tradeoff: cheap but unreliable = penalty
            cost_quality_penalty = 0.05 * max(0, cost_efficiency - success_rate)
            
            # Product-specific complexity adjustments
            product_complexity_bonus = 0.0
            if product_type == 1:  # Fridge - complex cooling systems
                product_complexity_bonus = 0.05 * success_rate
            elif product_type == 2:  # Oven - heating element complexity
                product_complexity_bonus = 0.04 * success_rate
            elif product_type == 3:  # Microwave - electronic components
                product_complexity_bonus = 0.06 * success_rate
            elif product_type == 4:  # Washing machine - mechanical + water systems
                product_complexity_bonus = 0.07 * success_rate
            
            # Urgency modifier: for urgent tasks, speed matters much more
            if urgency_level > 0.7:
                base_satisfaction += 0.15 * response_time
                base_satisfaction -= 0.10 * cost_efficiency
            
            # Geographic penalty increases with urgency
            geo_urgency_penalty = 0.1 * geographic_distance * urgency_level
            
            final_satisfaction = (
                base_satisfaction + 
                trust_speed_bonus - 
                cost_quality_penalty +
                product_complexity_bonus -
                geo_urgency_penalty
            )
            
            # Add realistic noise
            final_satisfaction += np.random.normal(0, 0.08)
            final_satisfaction = np.clip(final_satisfaction, 0.1, 1.0)
            
            X.append(features)
            y.append(final_satisfaction)
        
        return np.array(X), np.array(y)
    
    def _create_and_train_model(self):
        """Create and train neural network with synthetic data"""
        # Generate training data
        X, y = self._generate_synthetic_training_data(n_samples=2000)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Build model
        self.model = self._build_neural_model(X.shape[1])
        
        # Create callbacks
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=15,
            restore_best_weights=True,
            verbose=0
        )
        
        reduce_lr = keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=8,
            min_lr=0.0001,
            verbose=0
        )
        
        # Train model
        history = self.model.fit(
            X_scaled, y,
            validation_split=0.2,
            epochs=100,
            batch_size=32,
            callbacks=[early_stopping, reduce_lr],
            verbose=0
        )
        
        # Save model and scaler
        os.makedirs("models", exist_ok=True)
        self.model.save(self.model_path)
        joblib.dump(self.scaler, self.scaler_path)
        
        # Log training results
        final_loss = history.history['val_loss'][-1]
        final_mae = history.history['val_mae'][-1]
        logger.info(f"✅ Neural network trained! Val Loss: {final_loss:.4f}, Val MAE: {final_mae:.4f}")
    
    async def retrain_model(self, historical_data: List[Dict]):
        """Retrain neural network with real historical data"""
        if not historical_data:
            logger.warning("No historical data provided for retraining")
            return
        
        # Prepare real data
        X, y = self._prepare_real_training_data(historical_data)
        
        if len(X) < 50:
            logger.warning("Insufficient real data, mixing with synthetic data")
            X_synthetic, y_synthetic = self._generate_synthetic_training_data(1000)
            X = np.vstack([X, X_synthetic])
            y = np.concatenate([y, y_synthetic])
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Retrain model
        if self.model is None:
            self.model = self._build_neural_model(X.shape[1])
        
        # Train with real data
        self.model.fit(
            X_scaled, y,
            validation_split=0.15,
            epochs=50,
            batch_size=16,
            verbose=0
        )
        
        # Save updated model
        self.model.save(self.model_path)
        joblib.dump(self.scaler, self.scaler_path)
        logger.info("✅ Neural network retrained with real data!")
    
    def _prepare_real_training_data(self, historical_data: List[Dict]):
        """Convert real historical data to training format"""
        X, y = [], []
        
        for record in historical_data:
            agent = record.get("agent", {})
            requirements = record.get("requirements", {})
            satisfaction = record.get("customer_satisfaction", 0.5)
            
            features = self._extract_features_for_training(agent, requirements)
            X.append(features)
            y.append(satisfaction)
        
        return np.array(X), np.array(y)
    async def rank_agents(self, agents: List[Dict], requirements: Dict) -> List[Dict]:
        """
        Rank agents using neural network or fallback to weighted scoring
        """
        if not agents:
            return []
            
        ranked_agents = []
        
        for agent in agents:
            if self.model is not None:
                # Use neural network prediction
                score = self._predict_satisfaction_score(agent, requirements)
                agent["model_type"] = "neural_network"
                agent["model_confidence"] = "high" if score > 0.7 else "medium" if score > 0.4 else "low"
            else:
                # Fallback to weighted scoring
                score = self._calculate_weighted_score(agent, requirements)
                agent["model_type"] = "weighted_fallback"
                agent["model_confidence"] = "medium"
            
            agent["ranking_score"] = round(float(score), 3)
            agent["ranking_details"] = self._get_neural_ranking_explanation(agent, requirements)
            ranked_agents.append(agent)
        
        # Sort by score (highest first)
        return sorted(ranked_agents, key=lambda x: x["ranking_score"], reverse=True)
    
    def _predict_satisfaction_score(self, agent: Dict, requirements: Dict) -> float:
        """Use neural network to predict customer satisfaction score"""
        try:
            # Extract features
            features = self._extract_features_for_prediction(agent, requirements)
            
            # Scale features (reshape for single sample)
            features_scaled = self.scaler.transform(features.reshape(1, -1))
            
            # Neural network prediction
            prediction = self.model.predict(features_scaled, verbose=0)[0][0]
            
            # Ensure output is in valid range
            return float(np.clip(prediction, 0.0, 1.0))
            
        except Exception as e:
            logger.error(f"Neural network prediction failed: {e}")
            # Fallback to weighted scoring
            return self._calculate_weighted_score(agent, requirements)
    
    def _extract_features_for_prediction(self, agent: Dict, requirements: Dict) -> np.ndarray:
        """Extract 11 normalized features for neural network prediction"""
        
        # Check if this is a multi-service agent with sub-agents
        sub_agents = agent.get("sub_agents", {})
        
        if sub_agents:
            # Use helper methods for multi-service agent calculations
            trust_score = self._calculate_combined_trust_score(agent)
            cost_efficiency = self._calculate_combined_cost_score(agent, requirements)
            response_time_score = self._calculate_combined_response_score(agent, requirements)
            success_rate = self._calculate_combined_success_score(agent, requirements)
            availability = min(sub_agent.get("availability", 0.9) for sub_agent in sub_agents.values())
            compliance_score = self._calculate_combined_compliance_score(agent, requirements)
            
            # Experience - sum of total tasks from all sub-agents, normalized
            total_tasks_completed = sum(sub_agent.get("total_tasks_completed", 0) for sub_agent in sub_agents.values())
            experience_score = min(total_tasks_completed / 1000.0, 1.0)
            
            # Geographic distance - closest sub-agent
            geographic_distance = self._calculate_best_geographic_distance(agent, requirements)
            
        else:
            # Single agent calculations
            trust_score = agent.get("trust_score", 0.5)
            cost_efficiency = self._calculate_cost_score(agent, requirements)
            response_time_score = self._calculate_response_time_score(agent, requirements)
            success_rate = self._calculate_success_rate_score(agent, requirements)
            availability = self._calculate_availability_score(agent)
            compliance_score = self._calculate_compliance_score(agent, requirements)
            
            total_tasks_completed = agent.get("total_tasks_completed", 0)
            experience_score = min(total_tasks_completed / 1000.0, 1.0)
            
            # Geographic distance
            agent_country = agent.get("country", "US")
            customer_country = requirements.get("customer_country", "US")
            geographic_distance = 0.0 if agent_country == customer_country else 0.5
        
        # Common calculations for both single and multi-agent
        # Urgency level (normalized 0-1)
        urgency_level = requirements.get("urgency_level", 3) / 5.0
        
        # Agent type mapping (normalized 0-1)
        agent_type_str = agent.get("agent_type", "third_party")
        agent_type_mapping = {
            "manufacturer": 0, "vendor": 1, "repair": 2, 
            "logistics": 3, "third_party": 4
        }
        agent_type = agent_type_mapping.get(agent_type_str, 4) / 4.0
        
        # Product type mapping (normalized 0-1)
        product_type_str = requirements.get("product_type", "fridge")
        product_type_mapping = {
            "fridge": 0, "oven": 1, "microwave": 2, "washing_machine": 3
        }
        product_type = product_type_mapping.get(product_type_str, 0) / 3.0
        
        # Return 11 features as numpy array
        features = np.array([
            trust_score,
            cost_efficiency,
            response_time_score,
            success_rate,
            availability,
            compliance_score,
            experience_score,
            geographic_distance,
            urgency_level,
            agent_type,
            product_type
        ], dtype=np.float32)
        
        return features
    
    def _extract_features_for_training(self, agent: Dict, requirements: Dict) -> np.ndarray:
        """Extract features for training (same as prediction)"""
        return self._extract_features_for_prediction(agent, requirements)
    
    def _calculate_weighted_score(self, agent: Dict, requirements: Dict) -> float:
        """Fallback weighted scoring method"""
        scores = {}
        
        scores["trust_score"] = min(agent.get("trust_score", 0.5), 1.0)
        scores["cost_efficiency"] = self._calculate_cost_score(agent, requirements)
        scores["response_time"] = self._calculate_response_time_score(agent, requirements)
        scores["success_rate"] = self._calculate_success_rate_score(agent, requirements)
        scores["availability"] = self._calculate_availability_score(agent)
        scores["compliance"] = self._calculate_compliance_score(agent, requirements)
        
        return sum(scores[factor] * weight for factor, weight in self.weights.items())
    
    def _get_neural_ranking_explanation(self, agent: Dict, requirements: Dict) -> Dict[str, str]:
        """Generate explanation for neural network ranking"""
        explanation = {}
        
        # Basic info
        explanation["model"] = f"Neural Network ({agent.get('model_type', 'unknown')})"
        explanation["confidence"] = agent.get("model_confidence", "medium")
        explanation["score"] = f"Predicted Satisfaction: {agent.get('ranking_score', 0):.3f}"
        
        # Key factors
        explanation["trust"] = f"Trust: {agent.get('trust_score', 0.5):.2f}"
        explanation["load"] = f"Load: {agent.get('current_load', 0)}/{agent.get('max_concurrent_tasks', 5)}"
        explanation["experience"] = f"Tasks: {agent.get('total_tasks_completed', 0)}"
        explanation["agent_type"] = f"Type: {agent.get('agent_type', 'unknown').title()}"
        
        # Cost information
        fault_type = requirements.get("fault_type", "")
        cost_info = "Cost: Not available"
        for capability in agent.get("capabilities", []):
            if capability.get("service_type") == fault_type:
                cost_range = capability.get("cost_range", {})
                if cost_range:
                    cost_info = f"Cost: ${cost_range.get('min', 0)}-${cost_range.get('max', 0)}"
                break
        explanation["cost"] = cost_info
        
        # Neural network insight
        if self.model and hasattr(self.model, 'layers'):
            explanation["ai_insight"] = "AI detected optimal agent-task matching patterns"
        else:
            explanation["ai_insight"] = "Using traditional weighted scoring"
        
        return explanation
    
    # Keep all the original scoring methods for fallback and feature extraction
    
    def _calculate_cost_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate cost efficiency score (0-1)"""
        fault_type = requirements.get("fault_type")
        max_budget = requirements.get("max_budget", 10000)
        
        # Find the capability that matches the fault type
        matching_capability = None
        for capability in agent.get("capabilities", []):
            if capability.get("service_type") == fault_type:
                matching_capability = capability
                break
        
        if not matching_capability:
            return 0.0
        
        # Use minimum cost from cost range
        cost_range = matching_capability.get("cost_range", {})
        agent_cost = cost_range.get("min", max_budget)
        
        # Normalize: lower cost = higher score
        if agent_cost >= max_budget:
            return 0.1  # Penalty for exceeding budget
        
        return 1 - (agent_cost / max_budget)
    
    def _calculate_response_time_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate response time score (0-1)"""
        max_time = requirements.get("max_response_time", 72)  # 72 hours default
        agent_time = agent.get("average_response_time", max_time)
        
        if agent_time >= max_time:
            return 0.1  # Penalty for slow response
        
        return 1 - (agent_time / max_time)
    
    def _calculate_success_rate_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate success rate score from capabilities"""
        fault_type = requirements.get("fault_type")
        
        # Find matching capability
        for capability in agent.get("capabilities", []):
            if capability.get("service_type") == fault_type:
                return capability.get("success_rate", 0.5)
        
        return 0.5  # Default if no matching capability
    
    def _calculate_availability_score(self, agent: Dict) -> float:
        """Calculate availability score based on current load"""
        current_load = agent.get("current_load", 0)
        max_concurrent = agent.get("max_concurrent_tasks", 5)
        
        if current_load >= max_concurrent:
            return 0.0  # Fully loaded
        
        return 1 - (current_load / max_concurrent)
    
    def _calculate_compliance_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate compliance score"""
        customer_country = requirements.get("customer_country")
        agent_zones = agent.get("compliance_zones", [])
        
        # Check if agent supports customer's compliance requirements
        compliance_map = {
            "DE": "gdpr",  # Germany
            "IN": "pdpb",  # India
            "BR": "lgpd",  # Brazil
            "JP": "gdpr",  # Japan (assuming GDPR-like)
        }
        
        required_compliance = compliance_map.get(customer_country, "gdpr")
        
        if required_compliance in agent_zones:
            return 1.0
        elif "gdpr" in agent_zones:  # GDPR is often accepted globally
            return 0.8
        else:
            return 0.3  # Significant penalty for non-compliance
    
    def _get_ranking_explanation(self, agent: Dict, requirements: Dict) -> Dict[str, str]:
        """Generate explanation for ranking"""
        explanation = {}
        
        explanation["trust"] = f"Trust Score: {agent.get('trust_score', 0.5):.2f}/1.0"
        explanation["experience"] = f"Tasks Completed: {agent.get('total_tasks_completed', 0)}"
        explanation["load"] = f"Current Load: {agent.get('current_load', 0)}/{agent.get('max_concurrent_tasks', 5)}"
        
        # Find cost for the specific service
        fault_type = requirements.get("fault_type")
        cost_info = "Cost: Not available"
        for capability in agent.get("capabilities", []):
            if capability.get("service_type") == fault_type:
                cost_range = capability.get("cost_range", {})
                if cost_range:
                    cost_info = f"Cost: ${cost_range.get('min', 0)}-${cost_range.get('max', 0)}"
                break
        
        explanation["cost"] = cost_info
        
        return explanation
    
    def _calculate_combined_trust_score(self, agent: Dict) -> float:
        """Calculate combined trust score from all sub-agents"""
        sub_agents = agent.get("sub_agents", {})
        if not sub_agents:
            return agent.get("trust_score", 0.5)
        
        # Weighted average trust score
        total_trust = 0
        weights = {"manufacturer": 0.3, "vendor": 0.25, "repair": 0.3, "logistics": 0.15}
        
        for agent_type, sub_agent in sub_agents.items():
            trust = sub_agent.get("trust_score", 0.5)
            weight = weights.get(agent_type, 0.25)
            total_trust += trust * weight
        
        return min(total_trust, 1.0)
    
    def _calculate_combined_cost_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate combined cost efficiency from all sub-agents"""
        sub_agents = agent.get("sub_agents", {})
        if not sub_agents:
            return self._calculate_cost_score(agent, requirements)
        
        max_budget = requirements.get("max_budget", 10000)
        fault_type = requirements.get("fault_type")
        
        # Find best cost among all sub-agents
        best_cost = float('inf')
        for sub_agent in sub_agents.values():
            for capability in sub_agent.get("capabilities", []):
                if capability.get("service_type") == fault_type:
                    cost = capability.get("cost_range", {}).get("min", max_budget)
                    best_cost = min(best_cost, cost)
        
        if best_cost == float('inf'):
            return 0.0
        
        return max(0.0, 1 - (best_cost / max_budget))
    
    def _calculate_combined_response_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate combined response time from all sub-agents"""
        sub_agents = agent.get("sub_agents", {})
        if not sub_agents:
            return self._calculate_response_time_score(agent, requirements)
        
        max_time = requirements.get("max_response_time", 72)
        
        # Find fastest response among all sub-agents
        best_response = float('inf')
        for sub_agent in sub_agents.values():
            response_time = sub_agent.get("average_response_time", max_time * 3600) / 3600  # Convert to hours
            best_response = min(best_response, response_time)
        
        if best_response == float('inf'):
            return 0.5
        
        return max(0.0, 1 - (best_response / max_time))
    
    def _calculate_combined_success_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate combined success rate from all sub-agents"""
        sub_agents = agent.get("sub_agents", {})
        if not sub_agents:
            return self._calculate_success_rate_score(agent, requirements)
        
        fault_type = requirements.get("fault_type")
        
        # Find best success rate among all sub-agents
        best_success = 0.0
        for sub_agent in sub_agents.values():
            for capability in sub_agent.get("capabilities", []):
                if capability.get("service_type") == fault_type:
                    success = capability.get("success_rate", 0.0)
                    best_success = max(best_success, success)
        
        return best_success if best_success > 0 else 0.5
    
    def _calculate_combined_compliance_score(self, agent: Dict, requirements: Dict) -> float:
        """Calculate combined compliance from all sub-agents"""
        sub_agents = agent.get("sub_agents", {})
        if not sub_agents:
            return self._calculate_compliance_score(agent, requirements)
        
        customer_country = requirements.get("customer_country", "US")
        compliance_map = {"DE": "gdpr", "IN": "pdpb", "BR": "lgpd", "JP": "gdpr"}
        required_compliance = compliance_map.get(customer_country, "gdpr")
        
        # Check if any sub-agent has required compliance
        best_compliance = 0.0
        for sub_agent in sub_agents.values():
            compliance_zones = sub_agent.get("compliance_zones", [])
            if required_compliance in compliance_zones:
                best_compliance = 1.0
                break
            elif "gdpr" in compliance_zones:
                best_compliance = max(best_compliance, 0.8)
            else:
                best_compliance = max(best_compliance, 0.3)
        
        return best_compliance
    
    def _calculate_best_geographic_distance(self, agent: Dict, requirements: Dict) -> float:
        """Calculate best geographic distance from all sub-agents"""
        sub_agents = agent.get("sub_agents", {})
        if not sub_agents:
            agent_country = agent.get("country", "US")
            customer_country = requirements.get("customer_country", "US")
            return 0.0 if agent_country == customer_country else 0.5
        
        customer_country = requirements.get("customer_country", "US")
        
        # Find closest sub-agent
        best_distance = 1.0
        for sub_agent in sub_agents.values():
            agent_country = sub_agent.get("country", "US")
            distance = 0.0 if agent_country == customer_country else 0.5
            best_distance = min(best_distance, distance)
        
        return best_distance

    async def rank_agent_consortiums(self, agents: List[Dict], requirements: Dict) -> List[Dict]:
        """
        Rank agent consortiums (groups of 4 different agent types working together)
        Each ranking contains: 1 manufacturer + 1 vendor + 1 repair + 1 logistics
        """
        if not agents:
            return []
        
        # Group agents by type
        agents_by_type = {
            "manufacturer": [],
            "vendor": [],
            "repair": [],
            "logistics": []
        }
        
        for agent in agents:
            agent_type = agent.get("agent_type", "")
            if agent_type in agents_by_type:
                agents_by_type[agent_type].append(agent)
        
        # Check if we have agents of all 4 types
        missing_types = [t for t, agents_list in agents_by_type.items() if not agents_list]
        if missing_types:
            logger.warning(f"Missing agent types for consortiums: {missing_types}")
            return []
        
        # Limit to top agents per type to avoid combinatorial explosion
        max_agents_per_type = 3  # Adjust based on performance needs
        for agent_type in agents_by_type:
            if len(agents_by_type[agent_type]) > max_agents_per_type:
                # Pre-rank individual agents and take top ones
                ranked = await self.rank_agents(agents_by_type[agent_type], requirements)
                agents_by_type[agent_type] = ranked[:max_agents_per_type]
        
        # Generate consortiums (combinations of 4 different types)
        consortiums = []
        consortium_id = 1
        
        for manufacturer in agents_by_type["manufacturer"]:
            for vendor in agents_by_type["vendor"]:
                for repair in agents_by_type["repair"]:
                    for logistics in agents_by_type["logistics"]:
                        consortium = self._create_consortium(
                            consortium_id, manufacturer, vendor, repair, logistics, requirements
                        )
                        consortiums.append(consortium)
                        consortium_id += 1
                        
                        # Limit total consortiums to prevent performance issues
                        if len(consortiums) >= 20:
                            break
                    if len(consortiums) >= 20:
                        break
                if len(consortiums) >= 20:
                    break
            if len(consortiums) >= 20:
                break
        
        # Rank consortiums using neural network
        ranked_consortiums = []
        for consortium in consortiums:
            if self.model is not None:
                score = self._predict_consortium_satisfaction_score(consortium, requirements)
                consortium["model_type"] = "neural_network"
                consortium["model_confidence"] = "high" if score > 0.7 else "medium" if score > 0.4 else "low"
            else:
                score = self._calculate_consortium_weighted_score(consortium, requirements)
                consortium["model_type"] = "weighted_fallback"
                consortium["model_confidence"] = "medium"
            
            consortium["ranking_score"] = round(float(score), 3)
            consortium["ranking_details"] = self._get_consortium_ranking_explanation(consortium, requirements)
            ranked_consortiums.append(consortium)
        
        # Sort by score (highest first)
        return sorted(ranked_consortiums, key=lambda x: x["ranking_score"], reverse=True)
    
    def _create_consortium(self, consortium_id: int, manufacturer: Dict, vendor: Dict, 
                          repair: Dict, logistics: Dict, requirements: Dict) -> Dict:
        """Create a consortium from 4 different agent types"""
        
        # Calculate consortium name based on geographic coverage
        countries = list(set([
            manufacturer.get("country", ""),
            vendor.get("country", ""),
            repair.get("country", ""),
            logistics.get("country", "")
        ]))
        
        if len(countries) == 1:
            consortium_name = f"{countries[0]} National Alliance"
        elif len(countries) <= 2:
            consortium_name = f"{'-'.join(countries)} Regional Alliance"
        else:
            consortium_name = f"Global Multi-Country Alliance"
        
        return {
            "_id": f"consortium_{consortium_id:03d}",
            "name": f"{consortium_name} #{consortium_id}",
            "consortium_type": "multi_service_fellowship",
            "agent_type": "consortium",  # Special type for consortiums
            
            # The 4 different agent types working together
            "sub_agents": {
                "manufacturer": manufacturer,
                "vendor": vendor,
                "repair": repair,
                "logistics": logistics
            },
            
            # Combined metrics
            "trust_score": self._calculate_consortium_trust_score(manufacturer, vendor, repair, logistics),
            "current_load": self._calculate_consortium_load(manufacturer, vendor, repair, logistics),
            "max_concurrent_tasks": sum([
                manufacturer.get("max_concurrent_tasks", 5),
                vendor.get("max_concurrent_tasks", 5),
                repair.get("max_concurrent_tasks", 5),
                logistics.get("max_concurrent_tasks", 5)
            ]),
            "total_tasks_completed": sum([
                manufacturer.get("total_tasks_completed", 0),
                vendor.get("total_tasks_completed", 0),
                repair.get("total_tasks_completed", 0),
                logistics.get("total_tasks_completed", 0)
            ]),
            
            # Geographic coverage
            "geographic_coverage": countries,
            "country": manufacturer.get("country", "GLOBAL"),  # Primary country for distance calc
            
            # Combined capabilities
            "capabilities": self._combine_consortium_capabilities(
                manufacturer, vendor, repair, logistics, requirements
            ),
            
            # Combined compliance zones
            "compliance_zones": list(set(
                manufacturer.get("compliance_zones", []) +
                vendor.get("compliance_zones", []) +
                repair.get("compliance_zones", []) +
                logistics.get("compliance_zones", [])
            ))
        }
    
    def _calculate_consortium_trust_score(self, manufacturer: Dict, vendor: Dict, 
                                        repair: Dict, logistics: Dict) -> float:
        """Calculate weighted average trust score for consortium"""
        weights = {"manufacturer": 0.3, "vendor": 0.25, "repair": 0.3, "logistics": 0.15}
        agents = {"manufacturer": manufacturer, "vendor": vendor, "repair": repair, "logistics": logistics}
        
        total_trust = 0
        for agent_type, agent in agents.items():
            trust = agent.get("trust_score", 0.5)
            weight = weights[agent_type]
            total_trust += trust * weight
        
        return round(total_trust, 3)
    
    def _calculate_consortium_load(self, manufacturer: Dict, vendor: Dict, 
                                 repair: Dict, logistics: Dict) -> int:
        """Calculate total current load across all consortium members"""
        return sum([
            manufacturer.get("current_load", 0),
            vendor.get("current_load", 0),
            repair.get("current_load", 0),
            logistics.get("current_load", 0)
        ])
    
    def _combine_consortium_capabilities(self, manufacturer: Dict, vendor: Dict, 
                                       repair: Dict, logistics: Dict, requirements: Dict) -> List[Dict]:
        """Combine capabilities from all consortium members"""
        all_capabilities = []
        agents = {"manufacturer": manufacturer, "vendor": vendor, "repair": repair, "logistics": logistics}
        
        for agent_type, agent in agents.items():
            for capability in agent.get("capabilities", []):
                # Add agent type info to capability
                enhanced_capability = capability.copy()
                enhanced_capability["provided_by"] = agent_type
                enhanced_capability["provider_name"] = agent.get("name", f"Unknown {agent_type}")
                enhanced_capability["provider_country"] = agent.get("country", "Unknown")
                all_capabilities.append(enhanced_capability)
        
        return all_capabilities
    
    def _predict_consortium_satisfaction_score(self, consortium: Dict, requirements: Dict) -> float:
        """Use neural network to predict consortium satisfaction score"""
        try:
            # Extract features using existing method (consortium has sub_agents structure)
            features = self._extract_features_for_prediction(consortium, requirements)
            
            # Scale features
            features_scaled = self.scaler.transform(features.reshape(1, -1))
            
            # Neural network prediction
            prediction = self.model.predict(features_scaled, verbose=0)[0][0]
            
            # Consortium bonus: having all 4 types gives slight satisfaction boost
            consortium_bonus = 0.05  # 5% bonus for complete service coverage
            
            # Ensure output is in valid range
            return float(np.clip(prediction + consortium_bonus, 0.0, 1.0))
            
        except Exception as e:
            logger.error(f"Neural network prediction failed for consortium: {e}")
            return self._calculate_consortium_weighted_score(consortium, requirements)
    
    def _calculate_consortium_weighted_score(self, consortium: Dict, requirements: Dict) -> float:
        """Fallback weighted scoring for consortiums"""
        # Use existing weighted scoring method
        return self._calculate_weighted_score(consortium, requirements)
    
    def _get_consortium_ranking_explanation(self, consortium: Dict, requirements: Dict) -> Dict[str, str]:
        """Generate explanation for consortium ranking"""
        explanation = {}
        
        # Basic info
        explanation["model"] = f"Neural Network ({consortium.get('model_type', 'unknown')})"
        explanation["confidence"] = consortium.get("model_confidence", "medium")
        explanation["score"] = f"Predicted Satisfaction: {consortium.get('ranking_score', 0):.3f}"
        
        # Consortium-specific info
        sub_agents = consortium.get("sub_agents", {})
        explanation["consortium_structure"] = f"4-Agent Alliance: {', '.join(sub_agents.keys())}"
        explanation["geographic_coverage"] = f"Countries: {', '.join(consortium.get('geographic_coverage', []))}"
        explanation["trust"] = f"Combined Trust: {consortium.get('trust_score', 0.5):.2f}"
        explanation["total_load"] = f"Total Load: {consortium.get('current_load', 0)}/{consortium.get('max_concurrent_tasks', 20)}"
        explanation["total_experience"] = f"Combined Tasks: {consortium.get('total_tasks_completed', 0)}"
        
        # Cost information from best provider
        fault_type = requirements.get("fault_type", "")
        cost_info = "Cost: Not available"
        best_cost = float('inf')
        best_provider = "Unknown"
        
        for capability in consortium.get("capabilities", []):
            if capability.get("service_type") == fault_type:
                cost_range = capability.get("cost_range", {})
                if cost_range and cost_range.get("min", float('inf')) < best_cost:
                    best_cost = cost_range.get("min", 0)
                    max_cost = cost_range.get("max", 0)
                    best_provider = capability.get("provider_name", "Unknown")
                    country = capability.get("provider_country", "")
                    cost_info = f"Best Cost: ${best_cost}-${max_cost} ({best_provider}, {country})"
        
        explanation["cost"] = cost_info
        
        # Neural network insight
        if self.model and hasattr(self.model, 'layers'):
            explanation["ai_insight"] = "AI detected optimal multi-agent consortium synergy patterns"
        else:
            explanation["ai_insight"] = "Using traditional weighted scoring for consortium"
        
        return explanation
    
    async def rank_agent_consortiums_from_csv(self, customer_country: str = "US", 
                                             urgency_level: str = "medium", 
                                             product_type: str = "fridge") -> List[Dict]:
        """
        Load agents from CSV and rank consortiums for specific product type
        """
        import pandas as pd
        
        # Load agents from CSV
        try:
            df = pd.read_csv('agents_test_data.csv')
            
            # Filter by product type if column exists
            if 'product_type' in df.columns:
                # Filter agents that match the product type
                df_filtered = df[df['product_type'] == product_type]
                if len(df_filtered) < 4:  # Need at least 4 agents for consortium
                    # Fall back to all agents if not enough for specific product
                    df_filtered = df
            else:
                # If no product_type column, use all agents
                df_filtered = df
            
            # Convert to list of dicts
            agents = df_filtered.to_dict('records')
            
            # Prepare requirements
            requirements = {
                "customer_country": customer_country,
                "urgency_level": urgency_level,
                "product_type": product_type,
                "fault_type": "repair"  # Default
            }
            
            # Call the main consortium ranking method
            return await self.rank_agent_consortiums(agents, requirements)
            
        except Exception as e:
            logger.error(f"Error loading agents from CSV: {e}")
            return []

    async def rank_agent_consortiums(self, agents: List[Dict], requirements: Dict) -> List[Dict]:
        """
        Rank agent consortiums (groups of 4 different agent types working together)
        Each ranking contains: 1 manufacturer + 1 vendor + 1 repair + 1 logistics
        """
        if not agents:
            return []
        
        # Group agents by type
        agents_by_type = {
            "manufacturer": [],
            "vendor": [],
            "repair": [],
            "logistics": []
        }
        
        for agent in agents:
            agent_type = agent.get("agent_type", "")
            if agent_type in agents_by_type:
                agents_by_type[agent_type].append(agent)
        
        # Check if we have agents of all 4 types
        missing_types = [t for t, agents_list in agents_by_type.items() if not agents_list]
        if missing_types:
            logger.warning(f"Missing agent types for consortiums: {missing_types}")
            return []
        
        # Limit to top agents per type to avoid combinatorial explosion
        max_agents_per_type = 3  # Adjust based on performance needs
        for agent_type in agents_by_type:
            if len(agents_by_type[agent_type]) > max_agents_per_type:
                # Pre-rank individual agents and take top ones
                ranked = await self.rank_agents(agents_by_type[agent_type], requirements)
                agents_by_type[agent_type] = ranked[:max_agents_per_type]
        
        # Generate consortiums (combinations of 4 different types)
        consortiums = []
        consortium_id = 1
        
        for manufacturer in agents_by_type["manufacturer"]:
            for vendor in agents_by_type["vendor"]:
                for repair in agents_by_type["repair"]:
                    for logistics in agents_by_type["logistics"]:
                        consortium = self._create_consortium(
                            consortium_id, manufacturer, vendor, repair, logistics, requirements
                        )
                        consortiums.append(consortium)
                        consortium_id += 1
                        
                        # Limit total consortiums to prevent performance issues
                        if len(consortiums) >= 20:
                            break
                    if len(consortiums) >= 20:
                        break
                if len(consortiums) >= 20:
                    break
            if len(consortiums) >= 20:
                break
        
        # Rank consortiums using neural network
        ranked_consortiums = []
        for consortium in consortiums:
            if self.model is not None:
                score = self._predict_consortium_satisfaction_score(consortium, requirements)
                consortium["model_type"] = "neural_network"
                consortium["model_confidence"] = "high" if score > 0.7 else "medium" if score > 0.4 else "low"
            else:
                score = self._calculate_consortium_weighted_score(consortium, requirements)
                consortium["model_type"] = "weighted_fallback"
                consortium["model_confidence"] = "medium"
            
            consortium["ranking_score"] = round(float(score), 3)
            consortium["ranking_details"] = self._get_consortium_ranking_explanation(consortium, requirements)
            ranked_consortiums.append(consortium)
        
        # Sort by score (highest first)
        return sorted(ranked_consortiums, key=lambda x: x["ranking_score"], reverse=True)
    
    def _create_consortium(self, consortium_id: int, manufacturer: Dict, vendor: Dict, 
                          repair: Dict, logistics: Dict, requirements: Dict) -> Dict:
        """Create a consortium from 4 different agent types"""
        
        # Calculate consortium name based on geographic coverage
        countries = list(set([
            manufacturer.get("country", ""),
            vendor.get("country", ""),
            repair.get("country", ""),
            logistics.get("country", "")
        ]))
        
        if len(countries) == 1:
            consortium_name = f"{countries[0]} National Alliance"
        elif len(countries) <= 2:
            consortium_name = f"{'-'.join(countries)} Regional Alliance"
        else:
            consortium_name = f"Global Multi-Country Alliance"
        
        return {
            "_id": f"consortium_{consortium_id:03d}",
            "name": f"{consortium_name} #{consortium_id}",
            "consortium_type": "multi_service_fellowship",
            "agent_type": "consortium",  # Special type for consortiums
            
            # The 4 different agent types working together
            "sub_agents": {
                "manufacturer": manufacturer,
                "vendor": vendor,
                "repair": repair,
                "logistics": logistics
            },
            
            # Combined metrics
            "trust_score": self._calculate_consortium_trust_score(manufacturer, vendor, repair, logistics),
            "current_load": self._calculate_consortium_load(manufacturer, vendor, repair, logistics),
            "max_concurrent_tasks": sum([
                manufacturer.get("max_concurrent_tasks", 5),
                vendor.get("max_concurrent_tasks", 5),
                repair.get("max_concurrent_tasks", 5),
                logistics.get("max_concurrent_tasks", 5)
            ]),
            "total_tasks_completed": sum([
                manufacturer.get("total_tasks_completed", 0),
                vendor.get("total_tasks_completed", 0),
                repair.get("total_tasks_completed", 0),
                logistics.get("total_tasks_completed", 0)
            ]),
            
            # Geographic coverage
            "geographic_coverage": countries,
            "country": manufacturer.get("country", "GLOBAL"),  # Primary country for distance calc
            
            # Combined capabilities
            "capabilities": self._combine_consortium_capabilities(
                manufacturer, vendor, repair, logistics, requirements
            ),
            
            # Combined compliance zones
            "compliance_zones": list(set(
                manufacturer.get("compliance_zones", []) +
                vendor.get("compliance_zones", []) +
                repair.get("compliance_zones", []) +
                logistics.get("compliance_zones", [])
            ))
        }
    
    def _calculate_consortium_trust_score(self, manufacturer: Dict, vendor: Dict, 
                                        repair: Dict, logistics: Dict) -> float:
        """Calculate weighted average trust score for consortium"""
        weights = {"manufacturer": 0.3, "vendor": 0.25, "repair": 0.3, "logistics": 0.15}
        agents = {"manufacturer": manufacturer, "vendor": vendor, "repair": repair, "logistics": logistics}
        
        total_trust = 0
        for agent_type, agent in agents.items():
            trust = agent.get("trust_score", 0.5)
            weight = weights[agent_type]
            total_trust += trust * weight
        
        return round(total_trust, 3)
    
    def _calculate_consortium_load(self, manufacturer: Dict, vendor: Dict, 
                                 repair: Dict, logistics: Dict) -> int:
        """Calculate total current load across all consortium members"""
        return sum([
            manufacturer.get("current_load", 0),
            vendor.get("current_load", 0),
            repair.get("current_load", 0),
            logistics.get("current_load", 0)
        ])
    
    def _combine_consortium_capabilities(self, manufacturer: Dict, vendor: Dict, 
                                       repair: Dict, logistics: Dict, requirements: Dict) -> List[Dict]:
        """Combine capabilities from all consortium members"""
        all_capabilities = []
        agents = {"manufacturer": manufacturer, "vendor": vendor, "repair": repair, "logistics": logistics}
        
        for agent_type, agent in agents.items():
            for capability in agent.get("capabilities", []):
                # Add agent type info to capability
                enhanced_capability = capability.copy()
                enhanced_capability["provided_by"] = agent_type
                enhanced_capability["provider_name"] = agent.get("name", f"Unknown {agent_type}")
                enhanced_capability["provider_country"] = agent.get("country", "Unknown")
                all_capabilities.append(enhanced_capability)
        
        return all_capabilities
    
    def _predict_consortium_satisfaction_score(self, consortium: Dict, requirements: Dict) -> float:
        """Use neural network to predict consortium satisfaction score"""
        try:
            # Extract features using existing method (consortium has sub_agents structure)
            features = self._extract_features_for_prediction(consortium, requirements)
            
            # Scale features
            features_scaled = self.scaler.transform(features.reshape(1, -1))
            
            # Neural network prediction
            prediction = self.model.predict(features_scaled, verbose=0)[0][0]
            
            # Consortium bonus: having all 4 types gives slight satisfaction boost
            consortium_bonus = 0.05  # 5% bonus for complete service coverage
            
            # Ensure output is in valid range
            return float(np.clip(prediction + consortium_bonus, 0.0, 1.0))
            
        except Exception as e:
            logger.error(f"Neural network prediction failed for consortium: {e}")
            return self._calculate_consortium_weighted_score(consortium, requirements)
    
    def _calculate_consortium_weighted_score(self, consortium: Dict, requirements: Dict) -> float:
        """Fallback weighted scoring for consortiums"""
        # Use existing weighted scoring method
        return self._calculate_weighted_score(consortium, requirements)
    
    def _get_consortium_ranking_explanation(self, consortium: Dict, requirements: Dict) -> Dict[str, str]:
        """Generate explanation for consortium ranking"""
        explanation = {}
        
        # Basic info
        explanation["model"] = f"Neural Network ({consortium.get('model_type', 'unknown')})"
        explanation["confidence"] = consortium.get("model_confidence", "medium")
        explanation["score"] = f"Predicted Satisfaction: {consortium.get('ranking_score', 0):.3f}"
        
        # Consortium-specific info
        sub_agents = consortium.get("sub_agents", {})
        explanation["consortium_structure"] = f"4-Agent Alliance: {', '.join(sub_agents.keys())}"
        explanation["geographic_coverage"] = f"Countries: {', '.join(consortium.get('geographic_coverage', []))}"
        explanation["trust"] = f"Combined Trust: {consortium.get('trust_score', 0.5):.2f}"
        explanation["total_load"] = f"Total Load: {consortium.get('current_load', 0)}/{consortium.get('max_concurrent_tasks', 20)}"
        explanation["total_experience"] = f"Combined Tasks: {consortium.get('total_tasks_completed', 0)}"
        
        # Cost information from best provider
        fault_type = requirements.get("fault_type", "")
        cost_info = "Cost: Not available"
        best_cost = float('inf')
        best_provider = "Unknown"
        
        for capability in consortium.get("capabilities", []):
            if capability.get("service_type") == fault_type:
                cost_range = capability.get("cost_range", {})
                if cost_range and cost_range.get("min", float('inf')) < best_cost:
                    best_cost = cost_range.get("min", 0)
                    max_cost = cost_range.get("max", 0)
                    best_provider = capability.get("provider_name", "Unknown")
                    country = capability.get("provider_country", "")
                    cost_info = f"Best Cost: ${best_cost}-${max_cost} ({best_provider}, {country})"
        
        explanation["cost"] = cost_info
        
        # Neural network insight
        if self.model and hasattr(self.model, 'layers'):
            explanation["ai_insight"] = "AI detected optimal multi-agent consortium synergy patterns"
        else:
            explanation["ai_insight"] = "Using traditional weighted scoring for consortium"
        
        return explanation
    
# Create an alias for backward compatibility
AgentRankingService = NeuralAgentRankingService
