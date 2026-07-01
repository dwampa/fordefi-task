# Fordefi API Demo

Minimal Python client for the [Fordefi](https://docs.fordefi.com/) REST API that performs the two tasks end to end.

## Project layout

| File               | Purpose                                                        |
| ------------------ | -------------------------------------------------------------- |
| `fordefi_client.py`| REST client: P-256 request signing, vault/transaction helpers, state polling |
| `config.py`        | Inputs & constants (chains, token/contract addresses, amounts) |
| `main.py`          | CLI: `create-vault`, `transfer-usdc`, `wrap-eth`               |
| `requirements.txt` | Pinned dependencies                                            |
| `.env.example`     | Template for required environment variables                    |

## Prerequisites

- Python 3.13 (any 3.9+ with OpenSSL 3 works).
- A Fordefi **API User** (JWT access token + P-256 private key).
- A running, paired **API Signer** ([setup guide](https://docs.fordefi.com/developers/getting-started/set-up-an-api-signer)).