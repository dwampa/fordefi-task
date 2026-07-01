import base64
import json
import time
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

BASE_URL = "https://api.fordefi.com"


class FordefiClient:
    def __init__(self, access_token: str, private_pem_path: str,
                 base_url: str = BASE_URL, timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.access_token = access_token.strip()
        self.timeout = timeout
        pem = Path(private_pem_path).read_bytes()
        self._key = serialization.load_pem_private_key(pem, password=None)
        if not isinstance(self._key, ec.EllipticCurvePrivateKey):
            raise ValueError("private key is not an EC key")

    # ---- low level -------------------------------------------------------
    def _sign(self, path: str, timestamp_ms: str, body: str) -> str:
        message = f"{path}|{timestamp_ms}|{body}".encode("utf-8")
        der_sig = self._key.sign(message, ec.ECDSA(hashes.SHA256()))
        return base64.b64encode(der_sig).decode("utf-8")

    def _request(self, method: str, path: str,
                 body: Optional[Dict[str, Any]] = None,
                 sign: bool = False) -> requests.Response:
        url = self.base_url + path
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }
        raw_body = ""
        if body is not None:
            raw_body = json.dumps(body, separators=(",", ":"))

        if sign:
            ts = str(int(time.time() * 1000))
            headers["x-timestamp"] = ts
            headers["x-signature"] = self._sign(path, ts, raw_body)

        resp = requests.request(
            method, url, headers=headers,
            data=raw_body if body is not None else None,
            timeout=self.timeout,
        )
        return resp

    @staticmethod
    def _ok(resp: requests.Response) -> Dict[str, Any]:
        if not resp.ok:
            raise RuntimeError(
                f"{resp.request.method} {resp.url} -> {resp.status_code}\n{resp.text}"
            )
        return resp.json() if resp.text else {}

    # ---- vaults ----------------------------------------------------------
    def create_evm_vault(self, name: str) -> Dict[str, Any]:
        body = {"type": "evm", "name": name}
        return self._ok(self._request("POST", "/api/v1/vaults", body, sign=False))

    def get_vault(self, vault_id: str) -> Dict[str, Any]:
        return self._ok(self._request("GET", f"/api/v1/vaults/{vault_id}"))

    def get_vault_addresses(self, vault_id: str) -> Dict[str, Any]:
        return self._ok(
            self._request("GET", f"/api/v1/vaults/{vault_id}/addresses"))

    # ---- transactions ----------------------------------------------------
    def create_transaction(self, body: Dict[str, Any]) -> Dict[str, Any]:
        return self._ok(
            self._request("POST", "/api/v1/transactions", body, sign=True))

    def get_transaction(self, tx_id: str) -> Dict[str, Any]:
        return self._ok(self._request("GET", f"/api/v1/transactions/{tx_id}"))

    def wait_for_state(self, tx_id: str, target: str = "completed",
                       timeout_s: int = 300, interval_s: int = 5) -> Dict[str, Any]:
        terminal_bad = {"error_pushing_to_blockchain", "reverted", "aborted",
                        "canceled", "cancelled", "blocked", "stuck"}
        deadline = time.time() + timeout_s
        last = {}
        while time.time() < deadline:
            last = self.get_transaction(tx_id)
            state = last.get("state")
            print(f"  tx {tx_id} state={state}")
            if state == target or state in ("completed", "mined", "finalized"):
                return last
            if state in terminal_bad:
                raise RuntimeError(f"transaction reached bad state: {state}\n{json.dumps(last, indent=2)}")
            time.sleep(interval_s)
        raise TimeoutError(f"timed out waiting for {target}; last state={last.get('state')}")


def evm_address_from_vault(vault: Dict[str, Any]) -> Optional[str]:
    """Best-effort extraction of the EVM address from a vault object."""
    addr = vault.get("address")
    if isinstance(addr, str) and addr.startswith("0x"):
        return addr
    for key in ("addresses", "native_assets"):
        items = vault.get(key)
        if isinstance(items, list):
            for it in items:
                a = it.get("address") if isinstance(it, dict) else None
                if isinstance(a, str) and a.startswith("0x"):
                    return a
    return None
