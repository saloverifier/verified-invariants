/*
 * Certora spec for LayerZero EndpointV2's MessagingChannel.sol.
 *
 * Source: "LayerZero EndpointV2 Security Analysis Report and Formal
 * Verification Properties" (Certora, December 2023;
 * experiments/certora_reverify/SecurityReports/Reports/2023/12_01_2023_LayerZero_EndpointV2-FV.pdf),
 * EndpointV2.sol property 18 (verified):
 *
 *   "Integrity of the function deliver()/verify():
 *    ✅ Sets the correct payload hash into the right message origin and receiver."
 *
 * The payload-hash write is MessagingChannel._inbound (see conf `expose`);
 * the report's neutral-app assumption is mirrored by the empty
 * _assertAuthorized override in the conf harness. The report's Issue-10
 * (zero payload hash) is fixed in the current code: _inbound reverts on
 * EMPTY_PAYLOAD_HASH, so the rule needs no zero-hash exclusion.
 */

methods {
    function inbound(address receiver, uint32 srcEid, bytes32 sender, uint64 nonce, bytes32 payloadHash) external envfree;
    function getInboundPayloadHash(address receiver, uint32 srcEid, bytes32 sender, uint64 nonce) external returns (bytes32) envfree;
    function outbound(address sender, uint32 dstEid, bytes32 receiver) external returns (uint64) envfree;
    function outboundNonceOf(address sender, uint32 dstEid, bytes32 receiver) external returns (uint64) envfree;
}

rule verifySetsCorrectPayloadHash(address receiver, uint32 srcEid, bytes32 sender, uint64 nonce, bytes32 payloadHash) {
    inbound(receiver, srcEid, sender, nonce, payloadHash);

    assert getInboundPayloadHash(receiver, srcEid, sender, nonce) == payloadHash;
}

/*
 * Second rule, same report — EndpointV2.sol property 2 (verified):
 *
 *   ✅ "The outbound nonce can only increase by 1 at a time (or stay the same)."
 *
 * `_outbound` increments in an `unchecked` block, so the report's stated
 * assumption is encoded verbatim as a precondition:
 *   "No overflow of nonces: we assume transactions cannot revert because of
 *    overflows of the nonce increments (All nonces < 2^63)."
 */
rule outboundNonceIncrementsByOne(address sender, uint32 dstEid, bytes32 receiver) {
    uint64 beforeNonce;
    beforeNonce = outboundNonceOf(sender, dstEid, receiver);
    require beforeNonce < 9223372036854775808;

    uint64 returned;
    returned = outbound(sender, dstEid, receiver);

    uint64 afterNonce;
    afterNonce = outboundNonceOf(sender, dstEid, receiver);

    assert to_mathint(afterNonce) == beforeNonce + 1;
    assert returned == afterNonce;
}

/*
 * Third rule, same report — EndpointV2.sol property 13 (verified):
 *
 *   ✅ "Any action can only change the outbound nonce for at most a single
 *      triplet of sender, dst eid and receiver at a time."
 *
 * Checked against `_outbound`, the only writer of `outboundNonce`: any other
 * triplet's nonce must be untouched.
 */
rule outboundNonceChangesOnlyItsOwnTriplet(
    address sender,
    uint32 dstEid,
    bytes32 receiver,
    address otherSender,
    uint32 otherDstEid,
    bytes32 otherReceiver
) {
    require otherSender != sender || otherDstEid != dstEid || otherReceiver != receiver;

    uint64 beforeNonce;
    beforeNonce = outboundNonceOf(otherSender, otherDstEid, otherReceiver);

    outbound(sender, dstEid, receiver);

    uint64 afterNonce;
    afterNonce = outboundNonceOf(otherSender, otherDstEid, otherReceiver);

    assert beforeNonce == afterNonce;
}
