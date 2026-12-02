# BR Data MCP

Servidores [MCP](https://modelcontextprotocol.io/) que conectam agentes de IA, como o Claude, a **dados abertos brasileiros**. Em vez de colar tabelas no chat, você pergunta em português e o agente consulta a fonte oficial.

> **Status:** v0.1, em desenvolvimento ativo. Hoje cobre o IBGE; Banco Central e dados de transparência estão no roadmap.

## Por que existe

A maior parte dos servidores MCP que circulam trabalha com dados e APIs de outros países. Este projeto reúne fontes públicas do Brasil em um só lugar, com documentação em português, para que qualquer pessoa consiga usar IA com dados reais do país.

## Ferramentas disponíveis (v0.1, IBGE)

| Ferramenta | O que faz |
|---|---|
| `listar_estados` | Lista as UFs com sigla, nome e região |
| `buscar_municipios` | Busca municípios de uma UF, com filtro por nome |
| `consultar_municipio` | Consulta um município pelo código IBGE |
| `frequencia_nome` | Frequência de um primeiro nome por década (Censo) |

Exemplos de perguntas que o agente passa a conseguir responder:

- "Quais municípios de Minas Gerais têm 'santa' no nome?"
- "A qual estado e região pertence o município de código 3509502?"
- "Em que década o nome Maria foi mais registrado?"

## Instalação

Requisitos: Python 3.10 ou superior e o [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Lipeira/br-data-mcp.git
cd br-data-mcp
uv sync --extra dev
uv run pytest
```

## Usando com o Claude

**Claude Code:**

```bash
claude mcp add br-data -- uv --directory /CAMINHO/ATE/br-data-mcp run br-data-mcp
```

**Claude Desktop** (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "br-data": {
      "command": "uv",
      "args": ["--directory", "/CAMINHO/ATE/br-data-mcp", "run", "br-data-mcp"]
    }
  }
}
```

Troque `/CAMINHO/ATE/br-data-mcp` pelo caminho real da pasta no seu computador e reinicie o cliente.

## Roadmap

| Semana | Entrega |
|---|---|
| 1 | Servidor do IBGE (esta versão), testes e CI |
| 2 | Banco Central: câmbio, Selic e inflação |
| 3 | Dados de transparência e dados.gov.br, com tratamento de erros e limites de uso |
| 4 | Observabilidade com Langfuse/OpenTelemetry |
| 5 | Agente de demonstração e Space no Hugging Face |
| 6 | Documentação final, vídeo de apresentação e lançamento |

## Contribuindo

Contribuições são bem-vindas. Abra uma issue descrevendo a fonte de dados que você gostaria de ver aqui, ou envie um pull request com testes. Antes de enviar, rode:

```bash
uv run ruff check .
uv run pytest
```

## Aviso

Projeto pessoal e independente, sem vínculo com IBGE, Banco Central, Dataprev ou qualquer outro órgão. Os dados pertencem às suas fontes originais: consulte os termos de uso de cada API antes de usar em produção.

## Licença

[MIT](LICENSE)
