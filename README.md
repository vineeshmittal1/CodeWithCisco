# SmartFix Network: AI-Powered Smart Appliance Repair Coordination
SmartFix Network is a decentralized, AI-powered coordination and support system for smart appliance repair across diverse geographies. It leverages cutting-edge AI for intelligent agent selection and Web3 blockchain technology for secure, transparent agreement execution. The platform combines a chatbot-based ticketing system, neural network agent ranking, and smart contract automation to streamline multi-agent coordination.

## 📚 Table of Contents
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [How It Works](#how-it-works)
- [Installation](#installation)
- [Methodology](#methodology)
- [License](#license)

## 🚀 Features
- **Chatbot-Based Smart Ticketing**: 24/7 instant support with structured, error-free data collection using Gemini Flash AI.
- **AI-Powered Agent Ranking**: Neural network-driven optimal agent selection based on cost, availability, trust scores, and real-time metrics.
- **Blockchain Agreement Execution**: Tamper-proof smart contracts for secure multi-party coordination without intermediaries.
- **Agent Orchestration**: Automatic grouping and ranking of logistics, repair, parts supplier, and OEM agents.
- **Cross-Border Compliance**: Built-in regulatory compliance with GDPR, PDPB, and LGPD standards.
- **Real-Time Decision Making**: Dynamic agent selection tailored to each task based on live data.
- **Transparent Operations**: Blockchain ensures all parties can verify agreements and track execution.

## 🛠 Tech Stack

### Frontend
- **React.js**: Responsive and intuitive user interface

### Backend
- **FastAPI (Python)**: High-performance, scalable API server

### AI/ML
- **Gemini Flash**: Intelligent chatbot for ticketing
- **TensorFlow**: Custom neural network for agent ranking
- **scikit-learn**: Machine learning models for decision-making

### Web3 & Blockchain
- **Solidity**: Smart contract development
- **Remix IDE**: Contract development and testing
- **MetaMask**: Wallet integration
- **Sepolia Testnet**: Testing environment
- **Alchemy RPC**: Blockchain infrastructure

## 🏗 Architecture
The system operates through three core components:

1. **Smart Ticketing Layer**: AI chatbot autonomously generates structured problem data for efficient ticketing
2. **Agent Orchestration**: Neural network ranks and selects optimal agent groups (logistics, repair, parts supplier, OEM)
3. **Agreement Execution**: Smart contracts deployed on blockchain to securely lock and execute agent agreements

## 🔄 How It Works

1. **Issue Submission**: Users interact with the AI chatbot to report appliance issues
2. **Data Processing**: Chatbot structures the problem data with relevant metadata
3. **Agent Selection**: Neural network analyzes and ranks available agents based on:
   - Cost efficiency
   - Availability
   - Trust scores
   - Geographic proximity
   - Historical performance
4. **Contract Creation**: Smart contract is generated with agreed terms
5. **Execution**: Multi-party agreement is executed on blockchain, ensuring transparency and trust

## 🛠 Installation

1. **Clone the repository**:
```bash
git clone https://github.com/vineeshmittal1/CodeWithCisco.git
```

2. **Navigate to the project directory**:
```bash
cd CodeWithCisco
```

3. **Install backend dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

4. **Install frontend dependencies**:
```bash
cd ../frontend
npm install
```

5. **Set up environment variables**:
   - Create `.env` files in both backend and frontend directories
   - Add necessary API keys for Gemini Flash, Alchemy RPC, and other services

6. **Configure blockchain connection**:
   - Set up MetaMask wallet
   - Connect to Sepolia Testnet
   - Deploy smart contracts using Remix IDE

7. **Start the backend server**:
```bash
cd backend
uvicorn main:app --reload
```

8. **Start the frontend development server**:
```bash
cd frontend
npm start
```

## 📊 Methodology

### Data Collection
Meticulous gathering of agent metadata including:
- Cost structures and pricing models
- Availability schedules and response times
- Trust scores and historical ratings
- Geographic coverage and service areas
- Specialization areas and expertise levels

### Model Development
Custom neural network architecture featuring:
- Multi-layer perceptron for agent ranking
- Real-time data processing pipelines
- Dynamic decision-making algorithms
- Performance optimization and continuous learning

### Security & Compliance
- Privacy-first design principles
- GDPR compliance (European Union)
- PDPB compliance (India)
- LGPD compliance (Brazil)
- Advanced smart contract security auditing
- Encrypted data transmission and storage
