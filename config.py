"""Shared config / inputs loaded from environment (.env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")

ACCESS_TOKEN = os.environ.get("FORDEFI_ACCESS_TOKEN", "")
PRIVATE_PEM = os.environ.get("FORDEFI_PRIVATE_PEM", str(HERE / "private.pem"))

# ---- Task 1: USDC ----
UNICHAIN_CHAIN = "evm_unichain_mainnet"
UNICHAIN_USDC = "0x078D782b760474a361dDA0AF3839290b0EF57AD6"
USDC_RECIPIENT = os.environ.get("USDC_RECIPIENT", "")  # from .env
USDC_AMOUNT_BASE_UNITS = "1000000" 

# ---- Task 2: wrap ETH ----
SEPOLIA_CHAIN = "ethereum_sepolia"
SEPOLIA_WETH = "0x7b79995e5f793A07Bc00c21412e50Ecae098E7f9"
WRAP_ETH_WEI = "1000000000000000" 
WETH_DEPOSIT_SELECTOR = "0xd0e30db0"  # deposit()


def require_token() -> None:
    if not ACCESS_TOKEN:
        raise SystemExit(
            "FORDEFI_ACCESS_TOKEN is not set. Add it to fordefi-task/.env:\n"
            "  FORDEFI_ACCESS_TOKEN=eyJ...  (the API User JWT from the Fordefi console)"
        )


def require_recipient() -> None:
    if not USDC_RECIPIENT:
        raise SystemExit(
            "USDC_RECIPIENT is not set. Add it to fordefi-task/.env:\n"
            "  USDC_RECIPIENT=0x...  (recipient of the USDC transfer)"
        )
