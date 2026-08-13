/*
 * Source: drips-contracts@certora:certora/specs/Splits.spec, vendored at
 * upstream/Splits.spec — the spec behind Certora's "Formal Verification Report
 * of Radicle Drips Contracts"
 * (SecurityReports/Reports/2023/01_04_2023_Radicle_Drips-FV.pdf). It lives on
 * the protocol's `certora` branch, which a default clone does not fetch — see
 * README.md#the-search-that-must-happen-first.
 *
 * Upstream's harness hides the splits configuration behind a boolean selector
 * (`splitResults(e, userId, true, amount)`,
 * `getCurrSplitsReceiverLocaLength(e, true)`), with dummy functions to
 * populate the two lists. This pipeline has no such harness, so each rule
 * materializes the configuration explicitly — a `loop_iter`-length havoc'd
 * `SplitsReceiver[]` installed with `setSplits` — and upstream's
 * `require length == 1` / `require userId1 == userB_Id` /
 * `require weight1 <= 1000000` become requires over that array's elements.
 *
 * Upstream's `assetId` is the current code's `IERC20 erc20` — the audited
 * commit keyed balances by asset id, today's code keys them by token address.
 *
 * Rules needing the two-receiver configuration live in
 * projects/SplitsTwoReceivers/ (same vendored spec, loop_iter 2).
 */

methods {
    function setSplits(uint256 accountId, SplitsReceiver[] receivers) external envfree;
    function splitResults(uint256 accountId, SplitsReceiver[] currReceivers, uint128 amount)
        external returns (uint128, uint128) envfree;
    function give(uint256 accountId, uint256 receiver, address erc20, uint128 amt) external envfree;
    function splittable(uint256 accountId, address erc20) external returns (uint128) envfree;
    function split(uint256 accountId, address erc20, SplitsReceiver[] currReceivers) external returns (uint128, uint128) envfree;
    function collectable(uint256 accountId, address erc20) external returns (uint128) envfree;
    function hashSplits(SplitsReceiver[] receivers) external returns (bytes32) envfree;
}

/// @notice Calculate results of splitting an amount using the current splits configuration.
/// We verify that amount == collectableAmt + splitAmt
rule correctnessOfSplitResults(uint256 userId, uint128 amount) {
    SplitsReceiver[] receivers;
    setSplits(userId, receivers);

    uint128 collectableAmt;
    uint128 splitAmt;
    collectableAmt, splitAmt = splitResults(userId, receivers, amount);

    assert to_mathint(amount) == collectableAmt + splitAmt;
}

/// @notice The method give() gives amt amount of assetId funds from userId to receiver.
/// The splittable of any other user that is not receiver should not change.
rule splittableOfNonReceiverNotAffectedByGive(
    uint256 userId,
    uint256 receiver,
    uint256 otherUser,
    address assetId,
    uint128 amt
) {
    require otherUser != receiver;

    uint128 splittableBefore;
    splittableBefore = splittable(otherUser, assetId);

    give(userId, receiver, assetId, amt);

    uint128 splittableAfter;
    splittableAfter = splittable(otherUser, assetId);

    assert splittableAfter == splittableBefore;
}

/// @notice hashSplits() calculates the hash of the list of splits receivers.
/// Two calculated hashes are the same only if they got exactly the same input.
rule correctnessOfHashSplits() {
    SplitsReceiver[] receivers1;
    SplitsReceiver[] receivers2;

    bytes32 receiversHash1 = hashSplits(receivers1);
    bytes32 receiversHash2 = hashSplits(receivers2);

    assert (receiversHash1 == receiversHash2) =>
        ((receivers1[0].accountId == receivers2[0].accountId) && (receivers1[0].weight == receivers2[0].weight));
}

/// @notice Money is not lost or created in the system when split() is called.
/// userA splits to a single receiver userB; the four balances that can move
/// must sum to the same total before and after.
rule moneyNotLostOrCreatedDuringSplit(uint256 userA_Id, uint256 userB_Id, address assetId, uint128 amt) {
    SplitsReceiver[] receivers;
    require receivers[0].accountId == userB_Id;
    require receivers[0].weight <= 1000000;
    require userA_Id != userB_Id;

    setSplits(userA_Id, receivers);
    give(userA_Id, userA_Id, assetId, amt);

    uint128 userA_splittableBefore = splittable(userA_Id, assetId);
    uint128 userA_collectableBefore = collectable(userA_Id, assetId);
    uint128 userB_splittableBefore = splittable(userB_Id, assetId);
    uint128 userB_collectableBefore = collectable(userB_Id, assetId);

    uint128 userA_collectableAmt;
    uint128 userA_splitAmt;
    userA_collectableAmt, userA_splitAmt = split(userA_Id, assetId, receivers);

    uint128 userA_splittableAfter = splittable(userA_Id, assetId);
    uint128 userA_collectableAfter = collectable(userA_Id, assetId);
    uint128 userB_splittableAfter = splittable(userB_Id, assetId);
    uint128 userB_collectableAfter = collectable(userB_Id, assetId);

    assert to_mathint(userA_splittableBefore) + userA_collectableBefore + userB_splittableBefore + userB_collectableBefore
        == to_mathint(userA_splittableAfter) + userA_collectableAfter + userB_splittableAfter + userB_collectableAfter;
}

/// @notice Operations over one assetId1 should not affect anything related to
/// another assetId2: calling split() on userA with assetId1 must not affect the
/// splittable and collectable of any user's assetId2.
rule assetsDoNotInterfereEachOther(
    uint256 userA_Id,
    uint256 userB_Id,
    address assetId1,
    address assetId2,
    uint128 amt
) {
    require userA_Id != userB_Id;
    require assetId1 != assetId2;

    SplitsReceiver[] receivers;
    require receivers[0].accountId == userB_Id;
    setSplits(userA_Id, receivers);
    give(userA_Id, userA_Id, assetId1, amt);

    uint128 userA_splittableAssetId2_Before = splittable(userA_Id, assetId2);
    uint128 userA_collectableAssetId2_Before = collectable(userA_Id, assetId2);
    uint128 userB_splittableAssetId2_Before = splittable(userB_Id, assetId2);
    uint128 userB_collectableAssetId2_Before = collectable(userB_Id, assetId2);
    uint128 userB_collectableAssetId1_Before = collectable(userB_Id, assetId1);
    uint128 userB_splittableAssetId1_Before = splittable(userB_Id, assetId1);

    uint128 userA_collectableAmtAssetId1;
    uint128 userA_splitAmtAssetId1;
    userA_collectableAmtAssetId1, userA_splitAmtAssetId1 = split(userA_Id, assetId1, receivers);

    // The post-state reads are inlined into the assertions rather than bound to
    // `_After` locals as upstream does: with all six of upstream's assertions
    // carried across, twelve live uint128 locals put the generated function
    // over solc's stack limit ("Stack too deep"). Both forms read the same
    // view after the same call.
    assert splittable(userA_Id, assetId2) == userA_splittableAssetId2_Before;
    assert collectable(userA_Id, assetId2) == userA_collectableAssetId2_Before;

    assert splittable(userB_Id, assetId2) == userB_splittableAssetId2_Before;
    assert collectable(userB_Id, assetId2) == userB_collectableAssetId2_Before;

    assert collectable(userB_Id, assetId1) == userB_collectableAssetId1_Before;

    assert splittable(userB_Id, assetId1) >= userB_splittableAssetId1_Before;
}

/// @notice userA has splittable balance and one splits receiver - userB, then
/// split() is called on userA. The splittable balance of userB will increase.
rule splitReceiverShouldGetMoneyUponSplit(uint256 userA_Id, uint256 userB_Id, address assetId, uint128 amt) {
    require userA_Id != userB_Id;

    SplitsReceiver[] receivers;
    require receivers[0].accountId == userB_Id;
    require receivers[0].weight <= 1000000;
    require receivers[0].weight > 0;

    setSplits(userA_Id, receivers);
    give(userA_Id, userA_Id, assetId, amt);

    uint128 userA_splittableBefore = splittable(userA_Id, assetId);
    require userA_splittableBefore > 0;
    uint128 userB_splittableBefore = splittable(userB_Id, assetId);

    uint128 userA_collectableAmt;
    uint128 userA_splitAmt;
    userA_collectableAmt, userA_splitAmt = split(userA_Id, assetId, receivers);

    uint128 userB_splittableAfter = splittable(userB_Id, assetId);

    assert userB_splittableAfter > userB_splittableBefore;
}
