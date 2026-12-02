"""Servidor MCP com dados abertos brasileiros (v0.1: IBGE)."""

from __future__ import annotations

from urllib.parse import quote

from mcp.server.fastmcp import FastMCP

from br_data_mcp import ibge

mcp = FastMCP("br-data")


@mcp.tool()
async def listar_estados() -> list[dict]:
    """Lista os estados (UFs) do Brasil com id, sigla, nome e região."""
    raw = await ibge.get_json(f"{ibge.BASE_LOCALIDADES}/estados", {"orderBy": "nome"})
    return [ibge.simplify_state(item) for item in raw]


@mcp.tool()
async def buscar_municipios(uf: str, busca: str | None = None, limite: int = 50) -> dict:
    """Busca municípios de uma UF, com filtro opcional por parte do nome.

    Args:
        uf: Sigla do estado, por exemplo "SP" ou "pb".
        busca: Trecho do nome do município (ignora maiúsculas e acentos).
        limite: Máximo de resultados devolvidos (de 1 a 200).
    """
    sigla = ibge.normalize_uf(uf)
    raw = await ibge.get_json(
        f"{ibge.BASE_LOCALIDADES}/estados/{sigla}/municipios", {"orderBy": "nome"}
    )
    itens = [ibge.simplify_municipality(item) for item in raw]
    if busca:
        alvo = ibge.fold(busca)
        itens = [item for item in itens if alvo in ibge.fold(item["nome"])]
    limite = max(1, min(limite, 200))
    return {
        "uf": sigla,
        "total_encontrado": len(itens),
        "retornados": min(len(itens), limite),
        "municipios": itens[:limite],
    }


@mcp.tool()
async def consultar_municipio(codigo_ibge: int) -> dict:
    """Consulta um município pelo código IBGE de 7 dígitos (ex.: 3509502 para Campinas)."""
    raw = await ibge.get_json(f"{ibge.BASE_LOCALIDADES}/municipios/{codigo_ibge}")
    if not raw:
        raise ValueError(f"Nenhum município encontrado para o código {codigo_ibge}.")
    item = raw[0] if isinstance(raw, list) else raw
    return ibge.simplify_municipality(item)


@mcp.tool()
async def frequencia_nome(nome: str) -> dict:
    """Mostra quantas pessoas registraram um primeiro nome em cada década (Censo do IBGE)."""
    primeiro_nome = ibge.fold(nome).split()[0] if nome.strip() else ""
    if not primeiro_nome:
        raise ValueError("Informe um nome.")
    raw = await ibge.get_json(f"{ibge.BASE_NOMES}/{quote(primeiro_nome)}")
    resumo = ibge.summarize_names(raw)
    if resumo is None:
        raise ValueError(f"Não há dados do IBGE para o nome {nome!r}.")
    return resumo


def main() -> None:
    """Ponto de entrada: inicia o servidor via stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
