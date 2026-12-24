#!/bin/bash
# Linux x86_64. Needs curl, python3, objdump (binutils) and: pip install web3
set -e
cd "$(dirname "$0")"; T=$PWD/tools; mkdir -p $T ~/.avalanche-cli
[ -f ~/.avalanche-cli/config.json ] || echo '{}' > ~/.avalanche-cli/config.json
GH=https://github.com/ava-labs
[ -d $T/avalanchego-v1.14.0 ] || curl -sSLf $GH/avalanchego/releases/download/v1.14.0/avalanchego-linux-amd64-v1.14.0.tar.gz | tar xz -C $T
[ -x $T/avalanche ] || curl -sSLf $GH/avalanche-cli/releases/download/v1.9.7/avalanche-cli_1.9.7_linux_amd64.tar.gz | tar xz -C $T
curl -sSLf $GH/subnet-evm/releases/download/v0.8.0/subnet-evm_0.8.0_linux_amd64.tar.gz | tar xz -C $T subnet-evm
python3 patch_fdlimit.py $T/subnet-evm
cp avago.py $T/avago.sh; chmod +x $T/avago.sh
python3 setup_genesis.py
A="$T/avalanche"
$A network clean --skip-update-check >/dev/null 2>&1 || true
$A blockchain create acl --custom --custom-vm-path $T/subnet-evm --genesis genesis.json --sovereign=false --icm=false --evm-token TST --force --skip-update-check >create.log 2>&1
$A blockchain deploy acl --local --ewoq --avalanchego-path $T/avago.sh --num-nodes 2 --skip-update-check >deploy.log 2>&1
python3 test.py | tee results.txt
$A network stop --skip-update-check >/dev/null 2>&1
