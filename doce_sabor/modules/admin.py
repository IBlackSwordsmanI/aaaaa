import json
import threading
import time
import urllib.request
import urllib.error
from datetime import datetime

from rich.align import Align
from rich.console import Group
from rich.live import Live
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from config import (
    ARQUIVO_USUARIOS, ARQUIVO_ESTOQUE, ARQUIVO_RECEITAS,
    ARQUIVO_PRODUCAO, ANTHROPIC_API_KEY, PERGUNTAS_IA
)
from utils.data import carregar_json, _qtd, _und
from utils.input import aguardar_tecla
from ui import console, menu_live, tela_aviso, tela_aviso_auto



def menu_admin(nome_usuario):
    """Menu da área administrativa, acessível apenas ao usuário 'admin'."""
    while True:
        op = menu_live(
            ["Ver usuários", "Análise de produção", "Dashboard",
             "IA  —  Consultar dados", "↩  Voltar"],
            f"ADMINISTRAÇÃO  —  {nome_usuario}"
        )
        if op == 0:
            admin_ver_usuarios()
        elif op == 1:
            admin_analise_producao()
        elif op == 2:
            admin_dashboard()
        elif op == 3:
            admin_ia()
        elif op == 4:
            return



def admin_ver_usuarios():
    """Exibe tabela com todos os usuários cadastrados (senhas ocultadas)."""
    usuarios = carregar_json(ARQUIVO_USUARIOS)
    t = Table(title="👥 Usuários cadastrados", border_style="orchid1",
              header_style="bold orchid1", show_lines=True, width=64)
    t.add_column("#",       style="dim",       width=4,  justify="right")
    t.add_column("Usuário", style="white bold", width=16)
    t.add_column("Nome",    style="white",      width=22)
    t.add_column("E-mail",  style="dim",        width=28)

    for i, (usr, dados) in enumerate(usuarios.items(), 1):
        tag = " [bold hot_pink](admin)[/bold hot_pink]" if usr == "admin" else ""
        t.add_row(str(i), usr + tag, dados.get("nome", ""), dados.get("email", ""))

    console.clear()
    console.print(Align.center(t))
    console.print("\n[dim]Pressione ENTER para voltar...[/dim]")
    aguardar_tecla("enter")


def admin_analise_producao():
    """Exibe ranking das receitas por volume total de produção histórica."""
    historico = carregar_json(ARQUIVO_PRODUCAO)
    if not historico:
        tela_aviso(Text("Nenhuma produção registrada ainda.", style="yellow"), border="yellow")
        return

    totais: dict[str, int] = {}
    for dia, receitas in historico.items():
        for receita, qtd in receitas.items():
            totais[receita] = totais.get(receita, 0) + qtd

    ordenado = sorted(totais.items(), key=lambda x: x[1], reverse=True)

    t = Table(title="📊 Análise de produção — total histórico",
              border_style="orchid1", header_style="bold orchid1",
              show_lines=True, width=58)
    t.add_column("Pos.",    style="dim",       width=5,  justify="right")
    t.add_column("Receita", style="white bold", width=30)
    t.add_column("Total produzido", style="white", width=16, justify="right")

    medalhas = ["🥇", "🥈", "🥉"]
    for i, (receita, qtd) in enumerate(ordenado):
        pos = medalhas[i] if i < 3 else str(i + 1)
        t.add_row(pos, receita, str(qtd))

    console.clear()
    console.print(Align.center(t))
    console.print("\n[dim]Pressione ENTER para voltar...[/dim]")
    aguardar_tecla("enter")


def admin_dashboard():
    """Exibe gráfico de barras ASCII da produção diária dos últimos 14 dias."""
    historico = carregar_json(ARQUIVO_PRODUCAO)
    if not historico:
        tela_aviso(Text("Nenhuma produção registrada ainda.", style="yellow"), border="yellow")
        return

    def parse_data(d):
        try:
            return datetime.strptime(d, "%d/%m/%Y")
        except Exception:
            return datetime.min

    datas_ord  = sorted(historico.keys(), key=parse_data)[-14:]
    totais_dia = [(d, sum(historico[d].values())) for d in datas_ord]

    if not totais_dia:
        tela_aviso(Text("Sem dados suficientes.", style="yellow"), border="yellow")
        return

    max_val = max(v for _, v in totais_dia) or 1
    ALTURA  = 10
    COL_W   = 6

    console.clear()
    console.print(Align.center(
        Text("📈  Produção diária — últimos 14 dias", style="bold hot_pink")
    ))
    console.print("")

    linhas_graf = []
    for row in range(ALTURA, 0, -1):
        linha = ""
        threshold = (row / ALTURA) * max_val
        for _, val in totais_dia:
            if val >= threshold:
                linha += ("[hot_pink]█[/hot_pink]" + " " * (COL_W - 1))
            else:
                linha += " " * COL_W
        linhas_graf.append(linha)

    for i, row in enumerate(range(ALTURA, 0, -1)):
        eixo_y = f"{int((row / ALTURA) * max_val):>3} │"
        console.print(eixo_y + linhas_graf[i])

    console.print("    └" + "─" * (len(totais_dia) * COL_W))
    rotulos = "".join(d[0:5].center(COL_W) for d, _ in totais_dia)
    console.print("     " + rotulos)
    console.print("")

    t2 = Table(border_style="gray30", show_header=True,
               header_style="bold orchid1",
               width=min(10 + len(totais_dia) * 10, 100))
    t2.add_column("Data",  style="dim",   width=10)
    t2.add_column("Total", style="white", width=8, justify="right")
    for d, v in totais_dia:
        t2.add_row(d, str(v))
    console.print(Align.center(t2))

    console.print("\n[dim]Pressione ENTER para voltar...[/dim]")
    aguardar_tecla("enter")



def admin_ia():
    """Menu de consultas inteligentes usando a API Claude da Anthropic."""
    if ANTHROPIC_API_KEY == "SUA_CHAVE_AQUI":
        tela_aviso(
            Group(
                Text("⚠  Chave da API não configurada.", style="bold yellow"),
                Text(""),
                Text("Abra config/__init__.py e substitua", style="white"),
                Text('"SUA_CHAVE_AQUI"  pela sua chave da Anthropic (Claude).', style="plum1"),
                Text(""),
                Text("Obtenha em: console.anthropic.com", style="dim"),
            ),
            titulo="IA — Configuração necessária", border="yellow"
        )
        return

    while True:
        perguntas_menu = PERGUNTAS_IA + ["↩  Voltar"]
        idx = menu_live(perguntas_menu, "🤖  IA — O QUE DESEJA SABER?")
        if idx == len(PERGUNTAS_IA):
            return
        _consultar_ia(PERGUNTAS_IA[idx])


def _contexto_loja():
    """
    Constrói string de contexto com todos os dados da loja para enviar à IA.
    Agrega estoque, receitas e histórico de produção.
    """
    estoque   = carregar_json(ARQUIVO_ESTOQUE)
    receitas  = carregar_json(ARQUIVO_RECEITAS)
    historico = carregar_json(ARQUIVO_PRODUCAO)

    linhas_est = [f"  - {nome}: {_qtd(info)} {_und(info)}" for nome, info in estoque.items()]
    linhas_rec = []
    for nome, ings in receitas.items():
        ings_str = ", ".join(f"{k}:{v}" for k, v in ings.items())
        linhas_rec.append(f"  - {nome}: [{ings_str}]")

    totais: dict[str, int] = {}
    for dia, recs in historico.items():
        for r, q in recs.items():
            totais[r] = totais.get(r, 0) + q
    linhas_hist = [f"  - {r}: {q} produzidos"
                   for r, q in sorted(totais.items(), key=lambda x: x[1], reverse=True)]

    return (
        "ESTOQUE ATUAL:\n" + ("\n".join(linhas_est) or "  (vazio)") + "\n\n"
        "RECEITAS CADASTRADAS:\n" + ("\n".join(linhas_rec) or "  (nenhuma)") + "\n\n"
        "HISTÓRICO DE PRODUÇÃO (total):\n" + ("\n".join(linhas_hist) or "  (nenhum)")
    )


def _consultar_ia(pergunta):
    contexto = _contexto_loja()
    system   = (
        "Você é um assistente de gestão para uma confeitaria chamada Doce Sabor. "
        "Responda de forma direta e objetiva em português brasileiro. "
        "Seja conciso — máximo 3 parágrafos curtos."
    )
    user_msg = f"Dados da loja:\n\n{contexto}\n\nPergunta: {pergunta}"

    payload = json.dumps({
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 400,
        "system": system,
        "messages": [{"role": "user", "content": user_msg}]
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01"
        },
        method="POST"
    )

    spinners = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    spin_i   = 0
    resultado = {}

    def chamar_api():
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                resultado["ok"] = data["content"][0]["text"].strip()
        except urllib.error.HTTPError as e:
            codigo = e.code
            if codigo == 429:
                resultado["erro"] = ("Muitas requisições em pouco tempo.\n"
                                     "Aguarde alguns segundos e tente novamente.")
            elif codigo == 401:
                resultado["erro"] = "Chave de API inválida. Verifique ANTHROPIC_API_KEY."
            elif codigo == 529:
                resultado["erro"] = "Serviço temporariamente sobrecarregado. Tente em instantes."
            else:
                resultado["erro"] = f"Erro HTTP {codigo}: {e.reason}"
        except Exception as ex:
            resultado["erro"] = str(ex)

    t = threading.Thread(target=chamar_api, daemon=True)
    t.start()

    with Live(refresh_per_second=15, screen=True) as live:
        while t.is_alive():
            spin = spinners[spin_i % len(spinners)]
            spin_i += 1
            live.update(Align.center(
                Panel(
                    Align.center(Group(
                        Text("🤖  Consultando a IA...", style="bold orchid1"),
                        Text(""),
                        Text(f"{spin}  Aguarde...", style="bold white"),
                        Text(""),
                        Text(f'"{pergunta}"', style="dim italic"),
                    )),
                    border_style="plum1", width=60
                ),
                vertical="middle"
            ))
            time.sleep(0.07)
        t.join()

    if "ok" in resultado:
        tela_aviso(
            Group(
                Text(f"❓  {pergunta}", style="bold orchid1"),
                Text(""), Rule(style="gray30"), Text(""),
                Text(resultado["ok"], style="white"),
            ),
            titulo="🤖  Resposta da IA", border="orchid1",
            msg_rodape="Pressione ENTER para voltar..."
        )
    else:
        tela_aviso(
            Group(
                Text("✗  Não foi possível consultar a IA:", style="bold red"),
                Text(""),
                Text(resultado.get("erro", "Erro desconhecido"), style="yellow"),
            ),
            titulo="Erro na IA", border="red"
        )
