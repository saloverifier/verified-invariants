/*
 * Source: rocket-joe@HEAD:certora/spec/Staking.spec, vendored at
 * upstream/Staking.spec — the spec behind Certora's "Formal Verification of
 * Rocket Joe" report. Upstream is CVL1 (`env e;` inside the body,
 * methods-block entries without the `function` keyword); the rule below is
 * respelled in CVL2 with the env dropped, since `updateEmissionRate` does not
 * read the environment beyond its onlyOwner check.
 *
 * conf `setup` runs `harnessSetup()` before the rule, putting the contract in
 * the initialized/owned configuration the report assumes ("We assume the state
 * is initialized"); the engine starts from zero storage and never runs a
 * constructor, so without it every path reverts on onlyOwner. That is a
 * harness pre-state rather than part of the property, so it lives in the conf.
 */

methods {
    function updateEmissionRate(uint256 emissionRate) external;
    function rJoePerSec() external returns (uint256) envfree;
}

rule verify_updateEmissionRate() {
    uint256 emissionRate;
    updateEmissionRate(emissionRate);

    assert rJoePerSec() == emissionRate, "emission rate not updated";
}
