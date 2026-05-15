import time
import random

import keyboard
from rich.console import Console, Group
from rich.panel import Panel
from rich.align import Align
from rich.live import Live
from rich.text import Text
from rich.columns import Columns

from config import VERSAO
from utils.input import beep, aguardar_tecla, ler_texto_interativo, ler_numero_interativo

console = Console()



def logo():
    return Text("🍰 DOCE SABOR 🍰", style="bold hot_pink", justify="center")


def header(titulo):
    return Panel(Text(titulo, justify="center", style="bold hot_pink"),
                 border_style="gray30", height=3)


def render_menu(opcoes, selecionado, titulo,
                rodape="↑ ↓ navegar  |  ENTER selecionar"):
    itens = []
    for i, op in enumerate(opcoes):
        if i == selecionado:
            est, borda = "bold white", "plum1"
        else:
            est, borda = "dim", "gray30"
        itens.append(Align.center(Panel(
            Text(op, justify="center", style=est),
            width=40, border_style=borda
        )))
    tela = Group(
        header(titulo), Text(""),
        Align.center(logo()), Text(""),
        Align.center(Group(*itens)), Text(""),
        Text(rodape, style="dim", justify="center")
    )
    return Align.center(Panel(tela, border_style="plum1", width=76), vertical="middle")


def menu_live(opcoes, titulo):
    """
    Exibe um menu interativo de navegação e retorna o índice da opção escolhida.
    Teclas: ↑/↓ navegam, ENTER confirma.
    """
    selecionado = 0
    time.sleep(0.12)
    with Live(render_menu(opcoes, selecionado, titulo),
              refresh_per_second=30, screen=True) as live:
        while True:
            live.update(render_menu(opcoes, selecionado, titulo))
            ev = keyboard.read_event(suppress=True)
            if ev.event_type != keyboard.KEY_DOWN:
                continue
            if ev.name == "down":
                selecionado = (selecionado + 1) % len(opcoes)
                beep("click")
            elif ev.name == "up":
                selecionado = (selecionado - 1) % len(opcoes)
                beep("click")
            elif ev.name == "enter":
                beep("ok")
                time.sleep(0.05)
                return selecionado


def tela_aviso(conteudo, titulo="Aviso", border="yellow",
               msg_rodape="Pressione ENTER para continuar..."):
    """Exibe uma tela de aviso que aguarda ENTER para fechar."""
    console.clear()
    console.print(Panel(conteudo, title=titulo, border_style=border, width=66))
    console.print(f"\n[dim]{msg_rodape}[/dim]")
    aguardar_tecla("enter")


def tela_aviso_auto(conteudo, titulo="Aviso", border="yellow", segundos=2.0):
    """Exibe um aviso temporário que avança automaticamente após N segundos."""
    spinners = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    passos = int(segundos * 20)
    with Live(refresh_per_second=20, screen=True) as live:
        for i in range(passos):
            restante = segundos - (i / 20)
            spin = spinners[i % len(spinners)]
            painel = Align.center(
                Panel(
                    Group(
                        Text(""),
                        conteudo if isinstance(conteudo, (Text, Group)) else Text(str(conteudo)),
                        Text(""),
                        Text(f"{spin}  Continuando em {restante:.1f}s...", style="dim", justify="center"),
                    ),
                    title=titulo, border_style=border, width=66
                ),
                vertical="middle"
            )
            live.update(painel)
            time.sleep(0.05)


def tela_input_texto(titulo_tela, label, senha=False, sugestoes=None):
    """
    Exibe uma tela de campo de texto e retorna o valor digitado.
    Suporta autocomplete via TAB e modo senha (oculta caracteres).
    """
    hint = "ENTER confirma  |  ESC cancela  |  BACKSPACE apaga"
    if sugestoes:
        hint += "  |  TAB aceita sugestão"

    def build_ui(cursor, sugestao=""):
        elementos = [
            Text(titulo_tela, style="bold hot_pink"),
            Text(""), Text(label, style="white"), Text(""),
            Panel(Text(cursor, style="bold white"), width=44, border_style="white"),
        ]
        if sugestao:
            elementos.append(Text(f"  → {sugestao}", style="dim italic plum1"))
        elementos += [Text(""), Text(hint, style="dim")]

        return Align.center(Panel(
            Align.center(Group(*elementos)),
            border_style="plum1", width=72
        ), vertical="middle")

    with Live(build_ui("█"), refresh_per_second=30, screen=True) as live:
        return ler_texto_interativo(live, build_ui, senha=senha, sugestoes=sugestoes)


def tela_input_numero(titulo_tela, label):
    """Exibe uma tela de campo numérico e retorna o valor digitado como float."""
    def build_ui(cursor):
        return Align.center(Panel(
            Align.center(Group(
                Text(titulo_tela, style="bold hot_pink"),
                Text(""), Text(label, style="white"), Text(""),
                Panel(Text(cursor, style="bold white"), width=44, border_style="white"),
                Text(""), Text("ENTER confirma  |  BACKSPACE apaga", style="dim")
            )),
            border_style="plum1", width=72
        ), vertical="middle")

    with Live(build_ui("█"), refresh_per_second=30, screen=True) as live:
        return ler_numero_interativo(live, build_ui)



def loading_mensagens(mensagens, titulo="Inicializando...",
                      velocidade_min=0.35, velocidade_max=0.9):
    """
    Exibe uma tela de carregamento animada com barra de progresso.
    Cada etapa tem duração aleatória entre velocidade_min e velocidade_max.
    """
    spinners = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    total    = len(mensagens)
    BAR_W    = 30

    with Live(refresh_per_second=20, screen=True) as live:
        for idx, mensagem in enumerate(mensagens):
            duracao  = random.uniform(velocidade_min, velocidade_max)
            passos   = max(6, int(duracao * 20))
            spin_i   = 0

            for passo in range(passos + 1):
                progresso_msg = (passo / passos)
                progresso_tot = (idx + progresso_msg) / total
                filled = int(BAR_W * progresso_tot)
                barra  = "█" * filled + "░" * (BAR_W - filled)
                pct    = int(progresso_tot * 100)
                spin   = spinners[spin_i % len(spinners)]
                spin_i += 1

                painel = Align.center(
                    Panel(
                        Group(
                            Text(""),
                            Align.center(Text("🍰 DOCE SABOR 🍰", style="bold hot_pink")),
                            Text(""),
                            Align.center(Text(titulo, style="bold orchid1")),
                            Text(""),
                            Align.center(Text(f"{spin}  {mensagem}", style="bold white")),
                            Text(""),
                            Align.center(Text(f"{barra}{pct}%")),
                            Text(""),
                        ),
                        width=52, border_style="plum1",
                        title=f"[dim]{VERSAO}[/dim]"
                    ),
                    vertical="middle"
                )
                live.update(painel)
                time.sleep(duracao / passos)

    with Live(refresh_per_second=10, screen=True) as live:
        barra = "a" * BAR_W
        painel = Align.center(
            Panel(
                Group(
                    Text(""),
                    Align.center(Text("🍰 DOCE SABOR 🍰", style="bold hot_pink")),
                    Text(""),
                    Align.center(Text(titulo, style="bold orchid1")),
                    Text(""),
                    Align.center(Text("✔  Sistema pronto!", style="bold green")),
                    Text(""),
                    Align.center(Text.from_markup(f"[green]{barra}[/green]  [dim]100%[/dim]")),
                    Text(""),
                ),
                width=52, border_style="green",
                title=f"[dim]{VERSAO}[/dim]"
            ),
            vertical="middle"
        )
        live.update(painel)
        time.sleep(0.7)
