# verified-invariants

Properties the Salo verifier has proved on production Solidity. 33 rules and
invariants across eleven audited codebases, taken from each protocol's own
Certora spec or from the published audit report.

| Codebase | Contract | Properties proved |
| --- | --- | --- |
| OpenZeppelin | `AccessControl` | `onlyGrantCanGrant`, `grantRoleEffect`, `revokeRoleEffect`, `renounceRoleEffect` |
| Symbiotic | `Checkpoints` | `push256_Integrity` |
| Coinbase Smart Wallet | `MultiOwnable` | `newUserIndexGrowsBy1`, `newUserIndexMonotonicGrowth`, `OnlyOwnerOrSelf`, `noMoreThanNextOwnerIndex` |
| Lido | `DepositSecurityModule` | `quorumLeGuardian` |
| LayerZero EndpointV2 | `MessagingChannel` | `verifySetsCorrectPayloadHash`, `outboundNonceIncrementsByOne`, `outboundNonceChangesOnlyItsOwnTriplet` |
| Morpho Blue | `Morpho` | `nonceCannotDecrease`, `irmCannotBeDisabled`, `lltvCannotBeDisabled`, `onlyUserCanAuthorizeWithoutSig`, `lltvSmallerThanWad` |
| Aave Proof of Reserve | `ProofOfReserveAggregator` | `PoRFeedChange` |
| Reserve | `FixLib` | `plusCorrectness`, `toUintCorrectness` |
| Rocket Joe | `RocketJoeStaking` | `verify_updateEmissionRate` |
| Radicle Drips | `Splits` | `correctnessOfSplitResults`, `splittableOfNonReceiverNotAffectedByGive`, `correctnessOfHashSplits`, `moneyNotLostOrCreatedDuringSplit`, `assetsDoNotInterfereEachOther` |
| Uniswap v4 | `ProtocolFeeLibrary` | `test_getZeroForOneFee`, `test_FV_getZeroForOneFee`, `test_getOneForZeroFee`, `test_FV_getOneForZeroFee`, `test_FV_isValidProtocolFee_fee`, `test_FV_calculateSwapFee` |

## Layout

```
<Project>/
  <Contract>.spec   the spec, with its source in the header comment
  upstream/         the protocol's own spec, vendored unmodified
  manifest.json     per-rule provenance and the run command for each harness
  generated/<rule>/ the Solidity harness the verifier runs, plus its vacuity twin
```
