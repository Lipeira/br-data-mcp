"""Cliente e utilitários para as APIs públicas de dados do IBGE.

Este módulo não depende do SDK do MCP, o que facilita testar a lógica isoladamente.
"""

from __future__ import annotations

import unicodedata
from typing import Any

import httpx

BASE_LOCALIDADES = "https://servicodados.ibge.gov.br/api/v1/localidades"
BASE_NOMES = "https://servicodados.ibge.gov.br/api/v2/censos/nomes"
TIMEOUT = httpx.Timeout(15.0)

UFS = frozenset(
    {
        "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA",
        "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
    }
)


class IBGEError(RuntimeError):
    """Falha ao consultar a API do IBGE."""


async def get_json(url: str, params: dict[str, Any] | None = None) -> Any:
    """Faz um GET e devolve o JSON, convertendo falhas em IBGEError."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise IBGEError(f"O IBGE respondeu {exc.response.status_code} para {url}") from exc
        except httpx.HTTPError as exc:
            raise IBGEError(f"Falha ao consultar o IBGE: {exc}") from exc
        return response.json()


def fold(text: str) -> str:
    """Minúsculas e sem acentos, para comparar textos."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).lower().strip()


def normalize_uf(uf: str) -> str:
    """Valida e padroniza a sigla de uma UF (ex.: 'sp' vira 'SP')."""
    sigla = uf.strip().upper()
    if sigla not in UFS:
        raise ValueError(f"UF inválida: {uf!r}. Use a sigla de duas letras, por exemplo SP.")
    return sigla


def simplify_state(raw: dict[str, Any]) -> dict[str, Any]:
    """Reduz o JSON de um estado aos campos úteis."""
    return {
        "id": raw["id"],
        "sigla": raw["sigla"],
        "nome": raw["nome"],
        "regiao": (raw.get("regiao") or {}).get("nome"),
    }


def simplify_municipality(raw: dict[str, Any]) -> dict[str, Any]:
    """Reduz o JSON de um município aos campos úteis.

    A UF pode vir por caminhos diferentes (microrregião ou região imediata),
    então tentamos os dois antes de desistir.
    """
    micro = raw.get("microrregiao") or {}
    uf = (micro.get("mesorregiao") or {}).get("UF")
    if not uf:
        imediata = raw.get("regiao-imediata") or {}
        uf = (imediata.get("regiao-intermediaria") or {}).get("UF")
    uf = uf or {}
    return {
        "id": raw["id"],
        "nome": raw["nome"],
        "uf": uf.get("sigla"),
        "regiao": (uf.get("regiao") or {}).get("nome"),
    }


def summarize_names(raw: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Resume a frequência de um nome por década. Devolve None se não houver dados."""
    if not raw:
        return None
    entry = raw[0]
    res = entry.get("res") or []
    if not res:
        return None
    por_decada = [{"periodo": r["periodo"], "frequencia": r["frequencia"]} for r in res]
    pico = max(por_decada, key=lambda r: r["frequencia"])
    return {
        "nome": entry["nome"].title(),
        "total": sum(r["frequencia"] for r in por_decada),
        "periodo_pico": pico["periodo"],
        "por_decada": por_decada,
    }
