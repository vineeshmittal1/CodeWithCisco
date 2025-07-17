// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract ServiceContract {
    struct Agent {
        address id;
        string role;
        string objectiveHash;
        uint256 cost;
        string sla;
        bool verified;
        uint256 expectedCompletionTime;
    }

    address public owner;
    string public contractId;
    mapping(address => Agent) public agents;
    address[] public agentList;
    mapping(address => bool) public objectiveCompleted;
    mapping(address => bool) public fallbackTriggered;

    event ObjectiveCompleted(address agent);
    event AgentReplaced(address oldAgent, address newAgent);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not authorized");
        _;
    }

    modifier onlyAgent() {
        require(agents[msg.sender].id != address(0), "Not an agent");
        _;
    }

    constructor(string memory _contractId) {
        owner = msg.sender;
        contractId = _contractId;
    }

    function addAgent(
        address _id,
        string memory _role,
        string memory _objectiveHash,
        uint256 _cost,
        string memory _sla,
        uint256 _expectedCompletionTime
    ) public onlyOwner {
        agents[_id] = Agent(_id, _role, _objectiveHash, _cost, _sla, false, _expectedCompletionTime);
        agentList.push(_id);
    }

    function markObjectiveComplete() public onlyAgent {
        objectiveCompleted[msg.sender] = true;
        emit ObjectiveCompleted(msg.sender);
    }

    function verifyAgent(address _agent) public onlyOwner {
        agents[_agent].verified = true;
    }

    function replaceAgent(address oldAgent, address newAgent, string memory _role, string memory _objectiveHash, uint256 _cost, string memory _sla, uint256 _expectedCompletionTime) public onlyOwner {
        agents[newAgent] = Agent(newAgent, _role, _objectiveHash, _cost, _sla, false, _expectedCompletionTime);
        fallbackTriggered[oldAgent] = true;
        emit AgentReplaced(oldAgent, newAgent);
    }
}
