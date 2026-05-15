from rich.align import Align
from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.rule import Rule

from config import ARQUIVO_ESTOQUE, ARQUIVO_RECEITAS
from utils.data import carregar_json, salvar_json, _qtd, _und
from utils.input import aguardar_tecla
from ui import (
    console, menu_live, tela_aviso, tela_aviso_auto,
    tela_input_texto, tela_input_numero
)


def _receita_disponivel(receita, estoque):
    """
    Verifica se há estoque suficiente para produzir ao menos 1 unidade de uma receita.
    Retorna False se qualquer ingrediente estiver faltando ou zerado.
    """
    for ingrediente, qtd_necessaria in receita.items():
        info = estoque.get(ingrediente)
        if info is None or _qtd(info) < qtd_necessaria:
            return False
    return True


def menu_receitas():
    """Menu principal de gerenciamento de receitas."""
    while True:
        op = menu_live(["Criar Receita", "Remover Receita", "Voltar"], "RECEITAS")
        if op == 0:
            criar_receita()
        elif op == 1:
            remover_receita()
        elif op == 2:
            return


def criar_receita():
    """
    Fluxo completo de criação de nova receita.
    Coleta nome, ingredientes e salva após confirmação.
    """
    receitas_existentes = list(carregar_json(ARQUIVO_RECEITAS).keys())
    nome = tela_input_texto(
        "🍰 Nova Receita", "Nome da receita:",
        sugestoes=receitas_existentes if receitas_existentes else None
    )
    if not nome:
        return

    receitas = carregar_json(ARQUIVO_RECEITAS)
    if nome in receitas:
        op = menu_live([f'Sobrescrever "{nome}"', "↩  Cancelar"], "⚠ Receita já existe")
        if op == 1:
            return

    receita = selecionar_ingredientes(nome)
    if receita is None:
        tela_aviso_auto(Text("Criação cancelada", style="yellow"),
                        titulo="Cancelado", border="yellow", segundos=1.2)
        return
    if not receita:
        tela_aviso(Text("Nenhum ingrediente adicionado — receita não salva", style="red"),
                   border="red")
        return

    estoque = carregar_json(ARQUIVO_ESTOQUE)
    t = Table(border_style="white", show_header=True, width=54, header_style="bold orchid1")
    t.add_column("Ingrediente", style="white",  width=28)
    t.add_column("Qtd",         style="white",  width=10, justify="right")
    t.add_column("Un",          style="green",  width=8,  justify="center")
    for ing, v in receita.items():
        und = _und(estoque.get(ing, {}))
        t.add_row(ing, str(v), und)

    console.clear()
    console.print(Panel(
        Group(Text(f"🍰  {nome}", style="bold hot_pink"), Text(""), Align.center(t)),
        title="Confirmar receita", border_style="plum1", width=64
    ))

    conf = menu_live(["✔  Salvar receita", "✗  Cancelar"], "CONFIRMAÇÃO")
    if conf == 0:
        receitas[nome] = receita
        salvar_json(ARQUIVO_RECEITAS, receitas)
        tela_aviso_auto(Text(f"✔  Receita '{nome}' criada!", style="green"),
                        titulo="Receita salva", border="green", segundos=1.5)
    else:
        tela_aviso_auto(Text("Cancelado", style="yellow"),
                        titulo="Cancelado", border="yellow", segundos=1.0)


def selecionar_ingredientes(nome_receita):
    """
    Loop interativo para montar a lista de ingredientes de uma receita.
    Retorna dict {ingrediente: qtd}, None se cancelado, ou {} se vazio.
    """
    estoque = carregar_json(ARQUIVO_ESTOQUE)
    if not estoque:
        tela_aviso(Text("Estoque vazio! Adicione produtos antes de criar receitas.", style="red"),
                   border="red")
        return None

    receita      = {}
    ingredientes = list(estoque.keys())

    while True:
        adicionados = len(receita)
        titulo = (
            f"INGREDIENTES de '{nome_receita}'" if not adicionados
            else f"INGREDIENTES de '{nome_receita}'  ({adicionados} adicionado{'s' if adicionados > 1 else ''})"
        )

        opcoes_display = []
        for ing in ingredientes:
            if ing in receita:
                und = _und(estoque.get(ing, {}))
                opcoes_display.append(f"✔ {ing}  [{receita[ing]} {und}]")
            else:
                opcoes_display.append(ing)
        opcoes_display += ["✔  Finalizar e salvar", "✗  Cancelar criação"]

        idx = menu_live(opcoes_display, titulo)

        if opcoes_display[idx] == "✗  Cancelar criação":
            return None
        if opcoes_display[idx] == "✔  Finalizar e salvar":
            return receita

        ingrediente = ingredientes[idx]
        info        = estoque.get(ingrediente, {})
        qtd_disp    = _qtd(info)
        und         = _und(info)

        qtd = tela_input_numero(
            f"🍰 {nome_receita}",
            f"Quantidade de '{ingrediente}'  (estoque: {qtd_disp} {und}):"
        )
        receita[ingrediente] = qtd
        tela_aviso_auto(
            Text(f"✔  {ingrediente}: {qtd} {und} adicionado", style="green"),
            titulo="Ingrediente adicionado", border="green", segundos=1.0
        )


def remover_receita():
    """Fluxo de remoção de receita com confirmação dupla."""
    receitas = carregar_json(ARQUIVO_RECEITAS)
    nomes    = list(receitas.keys())
    if not nomes:
        tela_aviso(Text("Nenhuma receita cadastrada", style="yellow"), border="yellow")
        return

    idx = menu_live(nomes + ["↩  Voltar"], "REMOVER RECEITA")
    if idx == len(nomes):
        return

    nome_sel     = nomes[idx]
    ingredientes = receitas[nome_sel]
    estoque      = carregar_json(ARQUIVO_ESTOQUE)

    t = Table(border_style="red", show_header=True, width=50, header_style="bold orchid1")
    t.add_column("Ingrediente", style="white", width=26)
    t.add_column("Qtd",         style="white", width=10, justify="right")
    t.add_column("Un",          style="green", width=8,  justify="center")
    for ing, v in ingredientes.items():
        und = _und(estoque.get(ing, {}))
        t.add_row(ing, str(v), und)

    tela_aviso(
        Group(
            Text.from_markup(f"Receita: [bold hot_pink]{nome_sel}[/bold hot_pink]"),
            Text(""), Align.center(t), Text(""),
            Text("⚠  Esta ação não pode ser desfeita!", style="bold yellow"),
        ),
        titulo="Aviso de remoção", border="red",
        msg_rodape="Pressione ENTER para ver as opções..."
    )

    conf = menu_live(["✗  Sim, remover definitivamente", "↩  Não, manter receita"],
                     "TEM CERTEZA?")
    if conf == 0:
        receitas.pop(nome_sel, None)
        salvar_json(ARQUIVO_RECEITAS, receitas)
        tela_aviso_auto(Text(f"✔  Receita '{nome_sel}' removida.", style="green"),
                        titulo="Removida", border="green", segundos=1.5)
    else:
        tela_aviso_auto(Text("Operação cancelada — receita mantida", style="yellow"),
                        titulo="Cancelado", border="yellow", segundos=1.0)
