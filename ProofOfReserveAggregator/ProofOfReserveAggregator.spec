/*
 * Source: aave-proof-of-reserve@HEAD:certora/specs/aggregator.spec, vendored
 * at upstream/aggregator.spec — the spec behind Certora's "Formal Verification
 * Report of Aave Proof of Reserve" property 10.
 *
 * Upstream's `PoRFeedChange` quantifies over `method f` and states four
 * implications keyed on `f.selector`. This pipeline has no method
 * quantification, so the rule below is the f = enableProofOfReserveFeed arm;
 * conf.json records the other three.
 */

methods {
    function enableProofOfReserveFeed(address asset, address proofOfReserveFeed) external;
    function getProofOfReserveFeedForAsset(address asset) external returns (address) envfree;
    function getBridgeWrapperForAsset(address asset) external returns (address) envfree;
}

// modification to the PoR feed of assets
// if enableProofOfReserveFeed called -> price feed must be a non-zero address
rule PoRFeedChange(address asset, address PoRFeed, address wrapper) {
    // conf `expose`: the harness must be the owner to reach the onlyOwner entry
    // point, which the engine's zero storage does not give it (no constructor).
    takeOwnership(currentContract);

    address feedBefore = getProofOfReserveFeedForAsset(asset);
    address bridgeWrapperBefore = getBridgeWrapperForAsset(asset);

    enableProofOfReserveFeed(asset, PoRFeed);

    address feedAfter = getProofOfReserveFeedForAsset(asset);
    address bridgeWrapperAfter = getBridgeWrapperForAsset(asset);

    assert feedAfter != 0 && feedAfter == PoRFeed;
}
