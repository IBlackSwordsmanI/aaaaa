import difflib

from rich.align import Align
from rich.table import Table
from rich.text import Text
from rich.console import Group

from config import ARQUIVO_ESTOQUE, UNIDADES
from utils.data import carregar_json, salvar_json, _qtd, _und
from utils.input import aguardar_tecla
from ui import (
    console, menu_live, tela_aviso, tela_aviso_auto,
    tela_input_texto, tela_input_numero
)


def _sugerir_nome(nome, estoque):
    """
    Sugere um produto existente no estoque com nome similar (cutoff 70%).
    Usa difflib para detectar possíveis duplicatas ao adicionar produtos.
    """
    existentes = list(estoque.keys())
    if not existentes:
        return None
    matches = difflib.get_close_matches(
        nome.lower(), [e.lower() for e in existentes], n=1, cutoff=0.7)
    if matches:
        for e in existentes:
            if e.lower() == matches[0]:
                return e
    return None


def _tabela_estoque(estoque):
    """Constrói uma tabela Rich formatada com todos os produtos do estoque."""
    t = Table(title="📦 Estoque atual", border_style="hot_pink",
              header_style="bold orchid1", show_lines=True, width=62)
    t.add_column("#",       style="dim",       width=4,  justify="right")
    t.add_column("Produto", style="white bold", width=26)
    t.add_column("Qtd",     style="white",      width=10, justify="right")
    t.add_column("Unidade", style="green",      width=10, justify="center")

    for i, (nome, info) in enumerate(estoque.items(), 1):
        qtd = _qtd(info)
        und = _und(info)
        t.add_row(str(i), nome, f"{qtd:.3f}".rstrip("0").rstrip("."), und)
    return t


def menu_estoque():
    """
    Menu principal de gerenciamento de estoque.
    Opções: Adicionar produto, Remover/ajustar produto, Ver estoque, Voltar.
    """
    while True:
        op = menu_live(
            ["Adicionar produto", "Remover / ajustar produto", "Ver estoque", "Voltar"],
            "ESTOQUE"
        )

        if op == 0:
            _adicionar_produto()
        elif op == 1:
            _remover_ajustar_produto()
        elif op == 2:
            _ver_estoque()
        elif op == 3:
            return


def _adicionar_produto():
    estoque = carregar_json(ARQUIVO_ESTOQUE)
    nomes_existentes = list(estoque.keys())

    nome = tela_input_texto(
        "📦 Adicionar produto", "Nome do produto:",
        sugestoes=nomes_existentes if nomes_existentes else None
    )
    if not nome:
        return

    sugestao = _sugerir_nome(nome, estoque)
    if sugestao and sugestao.lower() != nome.lower():
        idx = menu_live(
            [f'Usar "{sugestao}" (já existe)', f'Criar "{nome}" mesmo assim'],
            "⚠ Produto similar encontrado"
        )
        if idx == 0:
            nome = sugestao

    if nome in estoque:
        info      = estoque[nome]
        und_atual = _und(info)
        qtd_atual = _qtd(info)
        qtd = tela_input_numero(
            "📦 Adicionar produto",
            f"Adicionar mais '{nome}'  (estoque: {qtd_atual} {und_atual}):"
        )
        estoque[nome] = {"qtd": round(qtd_atual + qtd, 4), "unidade": und_atual}
    else:
        idx_und = menu_live(UNIDADES, f"Unidade de medida para '{nome}'")
        unidade = UNIDADES[idx_und]
        qtd = tela_input_numero(
            "📦 Adicionar produto",
            f"Quantidade de '{nome}' ({unidade}):"
        )
        estoque[nome] = {"qtd": round(qtd, 4), "unidade": unidade}

    salvar_json(ARQUIVO_ESTOQUE, estoque)
    info = estoque[nome]
    tela_aviso_auto(
        Text(f"✔  {nome}: {info['qtd']} {info['unidade']}", style="green"),
        titulo="Produto adicionado", border="green", segundos=1.5
    )


def _remover_ajustar_produto():
    estoque = carregar_json(ARQUIVO_ESTOQUE)
    nomes   = list(estoque.keys())
    if not nomes:
        tela_aviso(Text("Estoque vazio", style="yellow"), border="yellow")
        return

    idx = menu_live(nomes + ["↩  Voltar"], "REMOVER / AJUSTAR PRODUTO")
    if idx == len(nomes):
        return

    nome_sel  = nomes[idx]
    info      = estoque[nome_sel]
    qtd_atual = _qtd(info)
    und_atual = _und(info)

    acao_idx = menu_live(
        [
            f"Remover quantidade  (atual: {qtd_atual} {und_atual})",
            "Remover produto inteiro do estoque",
            "↩  Cancelar"
        ],
        f"O QUE FAZER COM '{nome_sel}'?"
    )

    if acao_idx == 0:
        qtd_rem = tela_input_numero(
            "📦 Remover quantidade",
            f"Quanto remover de '{nome_sel}'  (max {qtd_atual} {und_atual}):"
        )
        if qtd_rem <= 0:
            tela_aviso(Text("Valor inválido.", style="red"), border="red")
            return
        if qtd_rem > qtd_atual:
            tela_aviso(
                Text(f"✗  Estoque insuficiente (tem {qtd_atual} {und_atual})", style="red"),
                border="red"
            )
            return
        nova_qtd = round(qtd_atual - qtd_rem, 4)
        if nova_qtd <= 0:
            del estoque[nome_sel]
            salvar_json(ARQUIVO_ESTOQUE, estoque)
            tela_aviso_auto(
                Text(f"✔  '{nome_sel}' zerado e removido do estoque", style="green"),
                titulo="Removido", border="green", segundos=1.5
            )
        else:
            estoque[nome_sel] = {"qtd": nova_qtd, "unidade": und_atual}
            salvar_json(ARQUIVO_ESTOQUE, estoque)
            tela_aviso_auto(
                Text(f"✔  '{nome_sel}': {nova_qtd} {und_atual} (removido {qtd_rem})", style="green"),
                titulo="Quantidade ajustada", border="green", segundos=1.5
            )

    elif acao_idx == 1:
        conf = menu_live(
            ["✗  Sim, remover produto inteiro", "↩  Não, cancelar"],
            f"REMOVER '{nome_sel}' COMPLETAMENTE?"
        )
        if conf == 0:
            del estoque[nome_sel]
            salvar_json(ARQUIVO_ESTOQUE, estoque)
            tela_aviso_auto(
                Text(f"✔  '{nome_sel}' removido do estoque", style="green"),
                titulo="Removido", border="green", segundos=1.5
            )


def _ver_estoque():
    estoque = carregar_json(ARQUIVO_ESTOQUE)
    console.clear()
    if estoque:
        console.print(Align.center(_tabela_estoque(estoque)))
    else:
        console.print(Align.center(Text("Estoque vazio", style="yellow")))
    console.print("\n[dim]Pressione ENTER para voltar...[/dim]")
    aguardar_tecla("enter")
