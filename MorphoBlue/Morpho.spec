/*
 * Source: morpho-blue@d09dd1c4:certora/specs/ConsistentState.spec, vendored at
 * upstream/ConsistentState.spec. Not included: the ghost/hook-backed sum
 * invariants and anything parameterized by a `MorphoHarness.Id` or
 * `MarketParams` struct (no cheatcode havocs a struct); conf
 * `spec_provenance` accounts for each one.
 *
 * The methods block keeps only the entries the rules below use. `Util` is
 * upstream's harness library, transcribed in conf `harness`.
 */

using Util as Util;

methods {
    function isIrmEnabled(address) external returns (bool) envfree;
    function isLltvEnabled(uint256) external returns (bool) envfree;
    function isAuthorized(address, address) external returns (bool) envfree;
    function nonce(address) external returns (uint256) envfree;

    function Util.wad() external returns (uint256) envfree;
}

invariant lltvSmallerThanWad(uint256 lltv)
    isLltvEnabled(lltv) => lltv < Util.wad()

rule nonceCannotDecrease(method f, env e, calldataarg args) filtered { f -> !f.isView } {
    address user;

    uint256 nonceBefore = nonce(user);

    f(e, args);

    uint256 nonceAfter = nonce(user);
    assert(nonceAfter == nonceBefore || nonceAfter == nonceBefore + 1);
}

rule irmCannotBeDisabled(method f, env e, calldataarg args) filtered { f -> !f.isView } {
    address irm;

     
    require isIrmEnabled(irm);

    f(e, args);

    assert isIrmEnabled(irm);
}

rule lltvCannotBeDisabled(method f, env e, calldataarg args) filtered { f -> !f.isView } {
    uint256 lltv;

     
    require isLltvEnabled(lltv);

    f(e, args);

    assert isLltvEnabled(lltv);
}

rule onlyUserCanAuthorizeWithoutSig(env e, method f, calldataarg data) filtered { f -> !f.isView && f.selector != sig:setAuthorizationWithSig(MorphoHarness.Authorization memory, MorphoHarness.Signature calldata).selector } {
    address user;
    address someone;

     
    require user != e.msg.sender;

    bool authorizedBefore = isAuthorized(user, someone);

    f(e, data);

    bool authorizedAfter = isAuthorized(user, someone);

    assert authorizedAfter == authorizedBefore;
}
