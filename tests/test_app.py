import pytest
from app import create_app

@pytest.fixture
def cliente(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()

def nova(c, titulo="Estudar SQL", prioridade="alta"):
    return c.post("/tarefas", data={"titulo": titulo, "prioridade": prioridade})

def test_criar(cliente):
    assert nova(cliente).status_code == 302
    assert "Estudar SQL" in cliente.get("/").text

def test_titulo_vazio(cliente):
    assert nova(cliente, "  ").status_code == 400

def test_filtro(cliente):
    nova(cliente)
    assert "Estudar SQL" not in cliente.get("/?prioridade=baixa").text

def test_concluir_e_excluir(cliente):
    nova(cliente)
    cliente.post("/tarefas/1/alternar")
    assert "Reabrir" in cliente.get("/").text
    cliente.post("/tarefas/1/excluir")
    assert "Estudar SQL" not in cliente.get("/").text

def test_inexistente(cliente):
    assert cliente.post("/tarefas/99/excluir").status_code == 404
