import json
import os


def carregar_json(nome):
    """Lê um arquivo JSON do disco e retorna seu conteúdo como dicionário Python."""
    if not os.path.exists(nome):
        return {}
    try:
        with open(nome, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def salvar_json(nome, dados):
    """Serializa um dicionário Python e grava no disco como arquivo JSON."""
    with open(nome, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)


def _qtd(info):
    if isinstance(info, dict):
        return float(info.get("qtd", 0))
    return float(info) if info is not None else 0.0


def _und(info):
    if isinstance(info, dict):
        return info.get("unidade", "un")
    return "un"
