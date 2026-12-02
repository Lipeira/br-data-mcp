import pytest

from br_data_mcp import ibge


def test_normalize_uf_aceita_minusculas_e_espacos():
    assert ibge.normalize_uf(" sp ") == "SP"


def test_normalize_uf_rejeita_sigla_invalida():
    with pytest.raises(ValueError):
        ibge.normalize_uf("XX")


def test_fold_remove_acentos_e_maiusculas():
    assert ibge.fold("  São Paulo ") == "sao paulo"


def test_simplify_municipality_via_microrregiao():
    raw = {
        "id": 3509502,
        "nome": "Campinas",
        "microrregiao": {
            "mesorregiao": {"UF": {"sigla": "SP", "regiao": {"nome": "Sudeste"}}}
        },
    }
    assert ibge.simplify_municipality(raw) == {
        "id": 3509502,
        "nome": "Campinas",
        "uf": "SP",
        "regiao": "Sudeste",
    }


def test_simplify_municipality_via_regiao_imediata():
    raw = {
        "id": 3509502,
        "nome": "Campinas",
        "microrregiao": None,
        "regiao-imediata": {
            "regiao-intermediaria": {"UF": {"sigla": "SP", "regiao": {"nome": "Sudeste"}}}
        },
    }
    assert ibge.simplify_municipality(raw)["uf"] == "SP"


def test_summarize_names_calcula_total_e_pico():
    raw = [
        {
            "nome": "MARIA",
            "res": [
                {"periodo": "1930[", "frequencia": 100},
                {"periodo": "[1930,1940[", "frequencia": 300},
            ],
        }
    ]
    resumo = ibge.summarize_names(raw)
    assert resumo["nome"] == "Maria"
    assert resumo["total"] == 400
    assert resumo["periodo_pico"] == "[1930,1940["


def test_summarize_names_sem_dados_devolve_none():
    assert ibge.summarize_names([]) is None
