// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract PiracyLedger {
    struct Registration {
        uint256 videoId;
        string fingerprintHash;
        uint256 timestamp;
    }

    struct Distribution {
        uint256 videoId;
        uint256 userId;
        string watermarkId;
        uint256 timestamp;
    }

    struct Leak {
        uint256 videoId;
        uint256 userId;
        uint256 timestamp;
    }

    mapping(uint256 => Registration) public registrations;
    Distribution[] public distributions;
    Leak[] public leaks;

    event VideoRegistered(uint256 indexed videoId, string fingerprintHash);
    event Distributed(uint256 indexed videoId, uint256 indexed userId, string watermarkId);
    event LeakDetected(uint256 indexed videoId, uint256 indexed userId);

    function registerVideo(uint256 _videoId, string memory _fingerprintHash) public {
        registrations[_videoId] = Registration(_videoId, _fingerprintHash, block.timestamp);
        emit VideoRegistered(_videoId, _fingerprintHash);
    }

    function logDistribution(uint256 _videoId, uint256 _userId, string memory _watermarkId) public {
        distributions.push(Distribution(_videoId, _userId, _watermarkId, block.timestamp));
        emit Distributed(_videoId, _userId, _watermarkId);
    }

    function logLeak(uint256 _videoId, uint256 _userId) public {
        leaks.push(Leak(_videoId, _userId, block.timestamp));
        emit LeakDetected(_videoId, _userId);
    }
}
