/*
 * Certora spec for Symbiotic's Checkpoints library (Trace256).
 *
 * Source: "Symbiotic Shared Security Protocol" formal verification report
 * (Certora, Sep 2024), Checkpoints module property P-01 push256_Integrity:
 * after push(key, value), latest() returns value.
 *
 * The library cannot be inherited, so conf `harness` supplies the Trace256
 * storage and the thin wrappers the spec methods map onto (see `expose`).
 */

methods {
    function push(uint48 key, uint256 value) external envfree;
    function latest() external returns (uint256) envfree;
    function pop() external returns (uint256) envfree;
    function length() external returns (uint256) envfree;
}

rule push256_Integrity(uint48 key, uint256 value) {
    push(key, value);
    assert latest() == value;
}
