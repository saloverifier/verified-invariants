/*
 * Source: smart-wallet@a4e83fd3:certora/specs/ERC4337Account.spec, vendored at
 * upstream/ERC4337Account.spec — the spec behind Certora's "Coinbase Wallet"
 * formal verification report. It covers the whole account contract; its
 * ERC-4337 entry-point rules are listed as dropped in conf.json, leaving the
 * three MultiOwnable rules below.
 *
 * Their `method f` quantifier is realized as a dispatch over MultiOwnable's
 * external methods; the two arms taking a dynamic `bytes` owner blob are
 * reported as dropped.
 */

methods {
    function addOwnerAddress(address owner) external;
    function addOwnerPublicKey(bytes32 x, bytes32 y) external;
    function isOwnerAddress(address account) external returns (bool) envfree;
    function nextOwnerIndex() external returns (uint256) envfree;
    function ownerAtIndex(uint256 index) external returns (bytes) envfree;
}

rule newUserIndexGrowsBy1(env e, method f) 
filtered { f -> f.selector != sig:initialize(bytes[]).selector }{
    uint256 _index = nextOwnerIndex();
    
    calldataarg args;
    f(e, args);
    
    uint256 index_ = nextOwnerIndex();

    assert index_ == _index || _index + 1 == to_mathint(index_),"index can increase by 1 only";
}

rule newUserIndexMonotonicGrowth(env e, method f){
    uint256 _index = nextOwnerIndex();
    
    calldataarg args;
    f(e, args);
    
    uint256 index_ = nextOwnerIndex();

    assert index_ >= _index,"next owner index cannot decrease";
}

rule OnlyOwnerOrSelf(env e, method f) filtered {
     
    f -> f.selector == sig:addOwnerAddress(address).selector 
        || f.selector == sig:addOwnerPublicKey(bytes32, bytes32).selector
        || f.selector == sig:removeOwnerAtIndex(uint256, bytes).selector
        || f.selector == sig:removeLastOwner(uint256, bytes).selector
        || f.selector == sig:upgradeToAndCall(address, bytes).selector 
} {
    bool ownerBefore = e.msg.sender == currentContract || isOwnerAddress(e.msg.sender);  

    calldataarg args;
    f@withrevert(e, args);
    bool isReverted = lastReverted;

    assert !isReverted => ownerBefore;
}

invariant noMoreThanNextOwnerIndex(uint256 i)
    i >= nextOwnerIndex() && nextOwnerIndex() < max_uint256 => ownerAtIndex(i).length == 0
