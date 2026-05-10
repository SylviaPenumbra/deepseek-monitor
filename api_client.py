import requests
from dataclasses import dataclass
from typing import Optional


BALANCE_URL = "https://api.deepseek.com/user/balance"


@dataclass
class BalanceInfo:
    currency: str
    total_balance: float
    granted_balance: float
    topped_up_balance: float


@dataclass
class BalanceResult:
    is_available: bool
    balance_infos: list[BalanceInfo]
    raw: dict


class DeepSeekClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    def get_balance(self) -> BalanceResult:
        try:
            resp = self.session.get(BALANCE_URL, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.RequestException as e:
            raise DeepSeekAPIError(f"请求失败: {e}") from e

        balance_infos = []
        for info in data.get("balance_infos", []):
            balance_infos.append(BalanceInfo(
                currency=info.get("currency", "CNY"),
                total_balance=float(info.get("total_balance", 0)),
                granted_balance=float(info.get("granted_balance", 0)),
                topped_up_balance=float(info.get("topped_up_balance", 0)),
            ))

        return BalanceResult(
            is_available=data.get("is_available", False),
            balance_infos=balance_infos,
            raw=data,
        )


class DeepSeekAPIError(Exception):
    pass
