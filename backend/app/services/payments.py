"""Simplified USDT BEP20 payment gateway integration."""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

import httpx

from ..core.config import settings
from ..models.entities import PaymentTransaction

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class PaymentIntent:
    user_reference: str
    amount: str
    address: str


class PaymentGateway:
    def __init__(self, rpc_endpoint: str | None) -> None:
        self.rpc_endpoint = rpc_endpoint

    async def verify_transaction(self, tx_hash: str) -> bool:
        if not self.rpc_endpoint:
            logger.warning("No BSC RPC endpoint configured; assuming transaction valid")
            return True
        payload = {
            "jsonrpc": "2.0",
            "method": "eth_getTransactionReceipt",
            "params": [tx_hash],
            "id": 1,
        }
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(self.rpc_endpoint, json=payload)
            response.raise_for_status()
            data = response.json()
            result = data.get("result")
            return bool(result and int(result.get("status", "0x0"), 16) == 1)

    async def poll_until_confirmed(self, tx: PaymentTransaction, interval: float = 10.0, retries: int = 12) -> bool:
        for attempt in range(retries):
            if await self.verify_transaction(tx.tx_hash):
                logger.info("Transaction %s confirmed", tx.tx_hash)
                return True
            await asyncio.sleep(interval)
        return False


def get_gateway() -> PaymentGateway:
    return PaymentGateway(rpc_endpoint=settings.binance_smart_chain_rpc)
