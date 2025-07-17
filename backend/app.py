from flask import Flask

# Create Flask app
app = Flask(__name__)

# In-memory stores
agents = {}           # {agent_id: {name, country, services, cost}}
workflows = {}        # {workflow_id: {...}}
contracts = {}        # {contract_id: {...}}
ledger = []           # list of event dicts

# Blueprint imports (to be implemented)
# from .routes.agent_routes import agent_bp
# from .routes.orchestrator_routes import orch_bp
# from .routes.contract_routes import contract_bp
# from .routes.ledger_routes import ledger_bp

# Register blueprints
# app.register_blueprint(agent_bp, url_prefix='/agents')
# app.register_blueprint(orch_bp, url_prefix='/orchestrate')\#
# app.register_blueprint(contract_bp, url_prefix='/contracts')
# app.register_blueprint(ledger_bp, url_prefix='/ledger')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)