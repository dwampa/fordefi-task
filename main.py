"""Fordefi API demo CLI.
  Task 1 - transfer 1 USDC on Unichain:
      python main.py create-vault --name unichain-usdc-vault
      python main.py transfer-usdc --vault-id <VAULT_ID>

  Task 2 - wrap 0.001 ETH into WETH on Ethereum Sepolia:
      python main.py create-vault --name sepolia-weth-vault
      python main.py wrap-eth --vault-id <VAULT_ID>
"""
import argparse
import json

import config
from fordefi_client import FordefiClient, evm_address_from_vault


def _client() -> FordefiClient:
    config.require_token()
    return FordefiClient(config.ACCESS_TOKEN, config.PRIVATE_PEM)


def _submit(c: FordefiClient, body: dict) -> None:
    print("Submitting transaction:\n", json.dumps(body, indent=2))
    tx = c.create_transaction(body)
    tx_id = tx.get("id")
    print("\nTX_ID:", tx_id, "| initial state:", tx.get("state"))
    final = c.wait_for_state(tx_id)
    print("\nFinal state:", final.get("state"))
    tx_hash = final.get("hash") or (final.get("transaction") or {}).get("hash")
    if tx_hash:
        print("Tx hash:", tx_hash)


def create_vault(c: FordefiClient, name: str) -> None:
    vault = c.create_evm_vault(name)
    print(json.dumps(vault, indent=2))
    print("\nVAULT_ID:", vault.get("id"))
    print("EVM_ADDRESS:", evm_address_from_vault(vault))


def transfer_usdc(c: FordefiClient, vault_id: str) -> None:
    """Task 1: ERC-20 transfer of 1 USDC on Unichain."""
    config.require_recipient()
    _submit(c, {
        "vault_id": vault_id,
        "type": "evm_transaction",
        "signer_type": "api_signer",
        "details": {
            "type": "evm_transfer",
            "to": config.USDC_RECIPIENT,
            "asset_identifier": {
                "type": "evm",
                "details": {
                    "type": "erc20",
                    "token": {
                        "chain": config.UNICHAIN_CHAIN,
                        "hex_repr": config.UNICHAIN_USDC,
                    },
                },
            },
            "value": {"type": "value", "value": config.USDC_AMOUNT_BASE_UNITS},
        },
        "note": "Transfer 1 USDC on Unichain",
    })


def wrap_eth(c: FordefiClient, vault_id: str) -> None:
    """Task 2: raw call to WETH.deposit() on Ethereum Sepolia."""
    _submit(c, {
        "vault_id": vault_id,
        "type": "evm_transaction",
        "signer_type": "api_signer",
        "details": {
            "type": "evm_raw_transaction",
            "chain": config.SEPOLIA_CHAIN,
            "to": config.SEPOLIA_WETH,
            "value": config.WRAP_ETH_WEI,
            "data": {"type": "hex", "hex_data": config.WETH_DEPOSIT_SELECTOR},
        },
        "note": "Wrap 0.001 ETH -> WETH on Sepolia",
    })


def main() -> None:
    parser = argparse.ArgumentParser(description="Fordefi API demo CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_vault = sub.add_parser("create-vault", help="create an EVM vault")
    p_vault.add_argument("--name", required=True, help="vault name")

    p_usdc = sub.add_parser("transfer-usdc", help="Task 1: transfer 1 USDC on Unichain")
    p_usdc.add_argument("--vault-id", required=True)

    p_wrap = sub.add_parser("wrap-eth", help="Task 2: wrap ETH -> WETH on Sepolia")
    p_wrap.add_argument("--vault-id", required=True)

    args = parser.parse_args()
    c = _client()
    if args.cmd == "create-vault":
        create_vault(c, args.name)
    elif args.cmd == "transfer-usdc":
        transfer_usdc(c, args.vault_id)
    elif args.cmd == "wrap-eth":
        wrap_eth(c, args.vault_id)


if __name__ == "__main__":
    main()
