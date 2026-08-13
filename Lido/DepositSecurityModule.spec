/*
 * Source: lido-dao@certora:contracts/certora/specs/DSM.spec, vendored at
 * upstream/DSM.spec. It lives on the repo's `certora` branch, not the default
 * one (see README.md#the-search-that-must-happen-first), and targets
 * DepositSecurityModule through Lido's `DepositSecurityModuleHarness`, whose
 * `getGuardianLength()` / `getGuardianQuorum()` accessors conf `harness`
 * reproduces.
 */

methods {
    function getGuardianQuorum() external returns (uint256) envfree;
    function getGuardianLength() external returns (uint256) envfree;
}

invariant quorumLeGuardian()
    getGuardianLength() >= getGuardianQuorum();
