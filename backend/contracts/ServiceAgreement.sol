pragma solidity ^0.8.0;

contract ServiceAgreement {
    address public user;
    address public agent;
    string public task;
    uint public slaHours;
    uint public penalty;
    bool public completed;

    constructor(address _user, address _agent, string memory _task, uint _slaHours, uint _penalty) {
        user = _user;
        agent = _agent;
        task = _task;
        slaHours = _slaHours;
        penalty = _penalty;
        completed = false;
    }

    function markCompleted() public {
        require(msg.sender == agent, "Only agent can mark complete");
        completed = true;
    }
}
