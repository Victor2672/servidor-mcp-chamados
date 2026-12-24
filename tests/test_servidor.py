import asyncio
import json
import sys
from pathlib import Path

import pytest
from mcp import Client, StdioServerParameters

import chamados
import servidor

RAIZ = Path(__file__).parent.parent


@pytest.fixture
def banco(tmp_path, monkeypatch):
    caminho = tmp_path / "teste.db"
    chamados.criar(caminho)
    monkeypatch.setattr(servidor, "BANCO", caminho)
    return caminho


def chamar(nome, **argumentos):
    """Conversa com o servidor pelo protocolo MCP, sem abrir outro programa."""
    async def rodar():
        async with Client(servidor.servidor) as cliente:
            return await cliente.call_tool(nome, argumentos)
    return asyncio.run(rodar())


def test_ferramentas_e_permissoes():
    async def rodar():
        async with Client(servidor.servidor) as cliente:
            return (await cliente.list_tools()).tools
    leitura = {f.name: f.annotations.read_only_hint for f in asyncio.run(rodar())}
    assert leitura == {"buscar_chamados": True, "ver_chamado": True, "resumo": True, "comentar_chamado": False}


def test_busca_com_filtros(banco):
    assert len(chamados.buscar(banco)) == len(chamados.EXEMPLOS)
    assert [c["id"] for c in chamados.buscar(banco, status="aberto", prioridade="alta")] == [1, 8]
    assert [c["id"] for c in chamados.buscar(banco, texto="ERRO 500")] == [5]
    assert [c["id"] for c in chamados.buscar(banco, texto="CLÍNICA")] == [3, 8]


@pytest.mark.parametrize("texto", ["%", "_", "' OR 1=1 --", "'; DROP TABLE chamados; --"])
def test_texto_da_busca_e_so_texto(banco, texto):
    assert chamados.buscar(banco, texto=texto) == []
    assert len(chamados.buscar(banco)) == len(chamados.EXEMPLOS)


def test_resumo(banco):
    assert json.loads(chamar("resumo").content[0].text) == {
        "por_status": {"aberto": 5, "em andamento": 2, "resolvido": 2}, "alta_prioridade_pendentes": 3,
    }


def test_comentar_nao_muda_o_chamado(banco):
    antes = chamados.ver(banco, 1)
    depois = json.loads(chamar("comentar_chamado", chamado_id=1, texto="  Pedi um print.  ").content[0].text)
    assert depois.pop("comentarios")[0]["texto"] == "Pedi um print."
    antes.pop("comentarios")
    assert depois == antes


@pytest.mark.parametrize("nome, argumentos, aviso", [
    ("ver_chamado", {"chamado_id": 999}, "não existe"),
    ("comentar_chamado", {"chamado_id": 999, "texto": "oi"}, "não existe"),
    ("comentar_chamado", {"chamado_id": 1, "texto": "   "}, "caracteres"),
    ("comentar_chamado", {"chamado_id": 1, "texto": "x" * 501}, "caracteres"),
    ("buscar_chamados", {"status": "inventado"}, ""),
])
def test_erros_viram_aviso(banco, nome, argumentos, aviso):
    resultado = chamar(nome, **argumentos)
    assert resultado.is_error
    assert aviso in resultado.content[0].text
    assert chamados.ver(banco, 1)["comentarios"] == []


def test_programa_de_verdade(tmp_path):
    """Inicia servidor.py como o assistente faz e conversa pela entrada e saída padrão."""
    async def rodar():
        programa = StdioServerParameters(
            command=sys.executable, args=[str(RAIZ / "servidor.py")], env={"CHAMADOS_DB": str(tmp_path / "novo.db")}
        )
        async with Client(programa, read_timeout_seconds=20) as cliente:
            return await cliente.call_tool("ver_chamado", {"chamado_id": 5})
    resultado = asyncio.run(rodar())
    assert json.loads(resultado.content[0].text)["titulo"] == "Erro 500 ao emitir nota"
