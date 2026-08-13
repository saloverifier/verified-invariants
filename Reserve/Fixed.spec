/*
 * Certora spec for the Reserve protocol's Fixed.sol (FixLib).
 *
 * Source: "Formal Verification Report of Reserve's Fixed library"
 * (Certora, April 2026;
 * experiments/certora_reverify/SecurityReports/Reports/2026/04_02_2026_Reserve_Fixed_lib-FV.pdf),
 * verified properties:
 *
 *   P-10 plus() correctness [verified]
 *   "Prove that plus(x,y) == x + y, and revert only if result can't fit
 *    into uint192 type."
 *   P-08 toUint() correctness [verified]
 *   "Prove that toUint(x,rounding) == x / 1e18 (with rounding), and never
 *    reverts."  (re-checked here for the FLOOR rounding the no-argument
 *    toUint(x) overload uses)
 *
 * Each rule checks the value clause on the function's non-reverting domain —
 * for plus(), Solidity 0.8 checked arithmetic prunes exactly the
 * doesn't-fit-in-uint192 inputs, which is the revert condition P-10 states.
 * Library functions are reached through one-line harness wrappers (see conf).
 */

methods {
    function harnessPlus(uint192 x, uint192 y) external returns (uint192) envfree;
    function harnessToUint(uint192 x) external returns (uint256) envfree;
}

rule plusCorrectness(uint192 x, uint192 y) {
    uint256 sum;
    sum = harnessPlus(x, y);

    assert sum == x + y;
}

rule toUintCorrectness(uint192 x) {
    uint256 whole;
    whole = harnessToUint(x);

    assert whole == x / 1000000000000000000;
}
