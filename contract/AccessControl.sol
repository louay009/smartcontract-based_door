pragma solidity ^0.8.19;

contract AccessControl {
    struct Badge {
        bool isAuthorized;
    }

    mapping(string => Badge) public badges;

    address public admin;

    constructor() {
        admin = msg.sender;
        badges["badge123"] = Badge(true);
        badges["badge456"] = Badge(true);
    }

    modifier onlyAdmin() {
        require(msg.sender == admin, "Not admin");
        _;
    }

    function authorizeBadge(string memory badgeId) public onlyAdmin {
        badges[badgeId] = Badge(true);
    }

    function revokeBadge(string memory badgeId) public onlyAdmin {
        badges[badgeId] = Badge(false);
    }

    function checkAccess(string memory badgeId, bool sensorOK) public view returns (bool) {
        if (!badges[badgeId].isAuthorized) return false;
        // Time restriction removed
        if (!sensorOK) return false;
        return true;
    }
}