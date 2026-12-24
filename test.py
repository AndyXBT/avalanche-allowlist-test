"""Role and allowlist tests on a local 2-node Avalanche L1. Reads the RPC URL from deploy.log."""
import json, re, time
from web3 import Web3
from eth_abi import encode
from eth_utils import keccak

url = re.search(r"http://127\.0\.0\.1:9650/ext/bc/\w+/rpc", open("deploy.log").read()).group(0)
n1, n2 = Web3(Web3.HTTPProvider(url)), Web3(Web3.HTTPProvider(url.replace(":9650", ":9652")))
A = {k: n1.eth.account.from_key(v["key"]) for k, v in json.load(open("accounts.json")).items()}
A["extra"] = n1.eth.account.create()
TX = "0x0200000000000000000000000000000000000002"
DEPLOY = "0x0200000000000000000000000000000000000000"
NAMES = {0: "None", 1: "Enabled", 2: "Admin", 3: "Manager"}

def role(lst, who, w3=n1):
    data = keccak(text="readAllowList(address)")[:4] + encode(["address"], [A[who].address])
    return NAMES[int.from_bytes(w3.eth.call({"to": lst, "data": data}), "big")]

def send(who, to=None, data=b"", value=0, w3=n1):
    a = A[who]
    tx = {"chainId": 99999, "nonce": w3.eth.get_transaction_count(a.address), "value": value, "data": data,
          "gas": 500000, "gasPrice": w3.eth.gas_price * 3}
    if to: tx["to"] = to
    try:
        h = w3.eth.send_raw_transaction(a.sign_transaction(tx).raw_transaction)
    except Exception as e:
        return "rejected at RPC: " + str(e)[:110], None
    r = w3.eth.wait_for_transaction_receipt(h, timeout=60)
    return ("mined, success" if r.status else "mined, FAILED"), r

def setrole(by, fn, target, lst=TX):
    data = keccak(text=fn + "(address)")[:4] + encode(["address"], [A[target].address])
    before = role(lst, target); res, _ = send(by, lst, data)
    print(f"  {by} calls {fn}({target}): {res} | role {before} -> {role(lst, target)}")

print("== 1. Roles at start (Transaction AllowList) ==")
print(" ", {k: role(TX, k) for k in A})
print("== 2. Transactions before any grant ==")
print("  owner (Admin):", send("owner", A["extra"].address, value=10**18)[0])
print("  enabled (still None):", send("enabled", A["none"].address, value=1)[0])
print("  same, via node 2:", send("enabled", A["none"].address, value=1, w3=n2)[0])
print("== 3. Role hierarchy ==")
setrole("owner", "setManager", "manager")
setrole("manager", "setEnabled", "enabled")
setrole("manager", "setAdmin", "extra")
setrole("manager", "setManager", "extra")
setrole("manager", "setNone", "owner")
setrole("enabled", "setEnabled", "extra")
print("== 4. Sending after the grant ==")
res, r = send("enabled", A["none"].address, value=12345, data=b"payment reference 7788")
print("  enabled:", res)
print("  none:", send("none", A["enabled"].address, value=1)[0])
print("== 5. Contract Deployer AllowList ==")
init = bytes.fromhex("600b600c600039600b6000f3" + "600060006000f060005500")  # factory: CREATE, store address in slot 0
print("  enabled is", role(TX, "enabled"), "for transactions,", role(DEPLOY, "enabled"), "for deploying")
print("  enabled deploys directly:", send("enabled", data=init)[0])
res, f = send("owner", data=init); print("  owner deploys a factory:", res)
def child(): return "0x" + n1.eth.get_storage_at(f.contractAddress, 0).hex()[-40:]
print("  enabled calls the factory:", send("enabled", f.contractAddress)[0], "| address created by factory:", child())
print("  owner calls the factory:", send("owner", f.contractAddress)[0], "| address created by factory:", child())
print("== 6. Revocation ==")
setrole("manager", "setNone", "enabled")
print("  enabled after removal:", send("enabled", A["none"].address, value=1)[0])
print("== 7. Reading from node 2, no login, no key ==")
t = n2.eth.get_transaction(r.transactionHash)
print("  sender:", t["from"] == A["enabled"].address, "| value:", t.value, "| input:", bytes(t.input).decode())
print("  recipient balance:", n2.eth.get_balance(A["none"].address))
