require("@nomicfoundation/hardhat-toolbox");

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
    solidity: "0.8.20",
    paths: {
        sources: "./app/blockchain/contracts",
        tests: "./app/blockchain/tests",
        cache: "./app/blockchain/cache",
        artifacts: "./app/blockchain/artifacts"
    }
};
