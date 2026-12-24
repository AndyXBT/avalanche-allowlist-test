# Avalanche L1 allow lists: a live local test

23 December 2026. A 2-node local network: AvalancheGo 1.14.0, Subnet-EVM 0.8.0, avalanche-cli 1.9.7, with the
Transaction and Contract Deployer AllowLists on from genesis. Throwaway keys, generated on each run.

## Results
| Test | Result |
|---|---|
| Sender not on the list | Rejected at RPC submission by both nodes |
| Admin grants Manager; Manager grants Enabled | Worked |
| Manager grants Admin or Manager, or removes the Admin | Transaction failed, role unchanged |
| Enabled changes another role | Failed |
| Allowed to send but not deploy: direct deployment | Mined as failed |
| Same account calls a factory contract that uses `CREATE` | Call succeeded, **no contract created** (address 0) |
| Admin calls the same factory | Contract created |
| Removing Enabled | Next transaction rejected |
| Reading from the second node, no login or key | Sender, value, input data and balance readable |

Raw output: `results.txt`.

## Changes needed to run it in a restricted container
- `patch_fdlimit.py` changes one constant in the official Subnet-EVM binary: the file descriptor limit required at
  startup (32768 to 20000). **The plugin tested is therefore not byte-identical to the release.** Allow list code is untouched.
- `avago.py` wraps AvalancheGo to lower the same limit, disable the low-disk shutdown and add two upgrade
  timestamps to the node config.

## Limits
- Local network on one machine, non-sovereign Subnet (`--sovereign=false`): the Validator Manager and PoA flow were not tested.
- Block verification with a modified or dishonest validator was not tested. Rejection here was at RPC submission.
- `validatorOnly` was not enabled, so the reading result says nothing about who may connect as a node. It shows what a
  client with RPC access to a node can read.
- No performance measurements.

## Steps to reproduce
Linux x86_64 with `curl`, `python3`, `binutils`:

```bash
pip install web3
bash run.sh
```

`run.sh` downloads the tools into `tools/`, generates accounts and genesis, deploys and runs `test.py`.
It runs `avalanche network clean`, which **deletes any local avalanche-cli network** on the machine.
It was replayed once from this folder on the same machine, not on a second clean machine.
