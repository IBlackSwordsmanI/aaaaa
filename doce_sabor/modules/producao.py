from datetime import datetime

from rich.console import Group
from rich.text import Text

from config import ARQUIVO_ESTOQUE, ARQUIVO_RECEITAS, ARQUIVO_PRODUCAO
from utils.data import carregar_json, salvar_json, _qtd, _und
from modules.receitas import _receita_disponivel
from ui import menu_live, tela_aviso, tela_aviso_auto, tela_input_numero


def registrar_producao(nome_receita, quantidade):
    """
    Registra uma produção no histórico diário (producao.json).
    Acumula quantidade se a receita já foi produzida no mesmo dia.
    """
    historico = carregar_json(ARQUIVO_PRODUCAO)
    hoje      = datetime.now().strftime("%d/%m/%Y")
    if hoje not in historico:
        historico[hoje] = {}
    historico[hoje][nome_receita] = (
        historico[hoje].get(nome_receita, 0) + quantidade
    )
    salvar_json(ARQUIVO_PRODUCAO, historico)


def menu_producao():
    """
    Fluxo de registro de produção com desconto automático do estoque.
    Valida estoque suficiente para todas as unidades a produzir.
    Receitas sem estoque são marcadas com '✗ (sem estoque)'.
    """
    receitas = carregar_json(ARQUIVO_RECEITAS)
    if not receitas:
        tela_aviso(Text("Nenhuma receita cadastrada", style="yellow"), border="yellow")
        return

    estoque = carregar_json(ARQUIVO_ESTOQUE)
    nomes   = list(receitas.keys())

    opcoes_display = []
    for nome in nomes:
        if _receita_disponivel(receitas[nome], estoque):
            opcoes_display.append(nome)
        else:
            opcoes_display.append(f"✗ (sem estoque)  {nome}")
    opcoes_display.append("↩  Voltar")

    idx = menu_live(opcoes_display, "PRODUÇÃO")
    if idx == len(nomes):
        return

    nome_escolhido = nomes[idx]
    receita        = receitas[nome_escolhido]
    qtd_prod       = tela_input_numero(
        "🏭 Produção",
        f"Quantas unidades de '{nome_escolhido}' produzir?"
    )

    faltando = []
    for ing, v_receita in receita.items():
        info       = estoque.get(ing)
        qtd_disp   = _qtd(info) if info is not None else 0.0
        und        = _und(info) if info is not None else "un"
        necessario = v_receita * qtd_prod
        if qtd_disp < necessario:
            faltando.append(
                f"{ing}  (precisa {necessario:.2f} {und}, tem {qtd_disp:.2f} {und})"
            )

    if faltando:
        tela_aviso(
            Group(*[Text(f"✗  {f}", style="red") for f in faltando]),
            titulo="⚠ Estoque insuficiente", border="red"
        )
        return

    for ing, v_receita in receita.items():
        info     = estoque[ing]
        nova_qtd = round(_qtd(info) - v_receita * qtd_prod, 4)
        if nova_qtd <= 0:
            del estoque[ing]
        else:
            if isinstance(info, dict):
                estoque[ing]["qtd"] = nova_qtd
            else:
                estoque[ing] = nova_qtd

    salvar_json(ARQUIVO_ESTOQUE, estoque)
    registrar_producao(nome_escolhido, int(qtd_prod))

    tela_aviso_auto(
        Text(f"✔  {int(qtd_prod)}x '{nome_escolhido}' produzido(s) com sucesso!", style="green"),
        titulo="Produção concluída", border="green", segundos=2.0
    )
