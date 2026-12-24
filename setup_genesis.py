"""Creates throwaway accounts and a Subnet-EVM genesis with both allow lists on; only `owner` is Admin."""
import json
from eth_account import Account
acc = {n: Account.create() for n in ["owner", "manager", "enabled", "none"]}
json.dump({n: {"address": a.address, "key": a.key.hex()} for n, a in acc.items()}, open("accounts.json", "w"))
allow = {"blockTimestamp": 0, "adminAddresses": [acc["owner"].address]}
config = {"chainId": 99999, "subnetEVMTimestamp": 0, "contractDeployerAllowListConfig": allow, "txAllowListConfig": allow,
          "feeConfig": {"gasLimit": 12000000, "targetBlockRate": 2, "minBaseFee": 25000000000, "targetGas": 15000000,
                        "baseFeeChangeDenominator": 36, "minBlockGasCost": 0, "maxBlockGasCost": 1000000,
                        "blockGasCostStep": 200000}}
for f in ["homestead", "eip150", "eip155", "eip158", "byzantium", "constantinople", "petersburg", "istanbul", "muirGlacier"]:
    config[f + "Block"] = 0
zero = "0x" + "00" * 32
json.dump({"config": config, "alloc": {a.address[2:]: {"balance": "0x52B7D2DCC80CD2E4000000"} for a in acc.values()},
           "nonce": "0x0", "timestamp": "0x0", "extraData": "0x00", "gasLimit": "0xB71B00", "difficulty": "0x0",
           "mixHash": zero, "coinbase": "0x" + "00" * 20, "number": "0x0", "gasUsed": "0x0", "parentHash": zero},
          open("genesis.json", "w"), indent=2)
print(acc["owner"].address)
