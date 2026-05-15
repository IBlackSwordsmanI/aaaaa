import hashlib
import os
import time

import keyboard
from rich.console import Group
from rich.align import Align
from rich.live import Live
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text

from config import ARQUIVO_USUARIOS, ADMIN_PADRAO, VERSAO
from utils.data import carregar_json, salvar_json
from utils.input import beep, aguardar_tecla
from ui import (
    logo, menu_live, tela_aviso, tela_aviso_auto,
    tela_input_texto
)


def hash_senha(senha):
    """Gera o hash SHA-256 de uma senha em texto plano."""
    return hashlib.sha256(senha.encode()).hexdigest()


def garantir_admin():
    """Garante que usuarios.json existe com o admin padrão."""
    if not os.path.exists(ARQUIVO_USUARIOS):
        salvar_json(ARQUIVO_USUARIOS, ADMIN_PADRAO)


def eh_admin(usuario):
    """Verifica se um usuário tem perfil de administrador."""
    return usuario == "admin"



def tela_login():
    """
    Tela principal de autenticação: Login, Cadastro ou Sair.
    Retorna (nome, usuario) em sucesso, ou (None, None) para Sair.
    """
    opcoes = ["LOGIN", "CADASTRO", "SAIR"]

    def render_login(sel, msg_erro=""):
        botoes = []
        for i, op in enumerate(opcoes[:2]):
            est = "bold white" if i == sel else "gray30"
            bs  = "plum1"     if i == sel else "gray15"
            botoes.append(Panel(Align.center(Text(op, style=est)),
                                border_style=bs, width=20))
        sair_sel   = (sel == 2)
        botao_sair = Panel(
            Align.center(Text("SAIR", style="bold white" if sair_sel else "gray30")),
            border_style="plum1" if sair_sel else "gray15", width=20
        )
        elementos = [
            Text(""), Align.center(logo()), Text(""),
            Text("Bem-vindo ao sistema de gestão", style="dim", justify="center"),
            Text(""),
            Align.center(Columns(botoes, align="center", expand=False)),
            Text(""), Align.center(botao_sair),
            Text(""),
        ]
        if msg_erro:
            elementos.append(Align.center(Text(f"✗  {msg_erro}", style="bold red")))
            elementos.append(Text(""))
        elementos.append(Text(VERSAO, style="dim", justify="center"))

        return Align.center(
            Panel(Align.center(Group(*elementos), vertical="middle"),
                  width=62, border_style="plum1", title="🎂 DOCE SABOR 🎂"),
            vertical="middle"
        )

    mensagem_erro = ""
    while True:
        selecionado = 0
        acao = None
        time.sleep(0.12)

        with Live(render_login(selecionado, mensagem_erro),
                  refresh_per_second=30, screen=True) as live:
            while True:
                live.update(render_login(selecionado, mensagem_erro))
                ev = keyboard.read_event(suppress=True)
                if ev.event_type != keyboard.KEY_DOWN:
                    continue
                if ev.name in ("right", "down"):
                    selecionado = (selecionado + 1) % 3
                    mensagem_erro = ""
                    beep("click")
                elif ev.name in ("left", "up"):
                    selecionado = (selecionado - 1) % 3
                    mensagem_erro = ""
                    beep("click")
                elif ev.name == "enter":
                    beep("ok")
                    time.sleep(0.05)
                    acao = selecionado
                    break

        if acao == 2:
            return None, None
        if acao == 1:
            _fazer_cadastro()
            mensagem_erro = ""
            continue
        if acao == 0:
            resultado = _fazer_login()
            if resultado is None:
                mensagem_erro = "Usuário ou senha incorretos."
                beep("erro")
                continue
            if resultado is False:
                mensagem_erro = ""
                continue
            return resultado


def _fazer_login():
    """
    Coleta credenciais e valida contra usuarios.json.
    Retorna (nome, usuario), None (credenciais erradas) ou False (cancelado).
    """
    usuario = tela_input_texto("🔐 Login", "Usuário:")
    if not usuario:
        return False

    senha = tela_input_texto("🔐 Login", f"Senha de '{usuario}':", senha=True)
    if not senha:
        return False

    usuarios = carregar_json(ARQUIVO_USUARIOS)
    if usuario in usuarios and usuarios[usuario]["senha"] == hash_senha(senha):
        nome = usuarios[usuario]["nome"]
        tela_aviso_auto(
            Text(f"✔  Bem-vindo, {nome}!", style="bold green"),
            titulo="Login bem-sucedido", border="green", segundos=1.5
        )
        return (nome, usuario)

    return None


def _fazer_cadastro():
    """
    Fluxo completo de cadastro de novo usuário.
    Valida nome único, e-mail, senha e confirmação.
    """
    nome = tela_input_texto("📝 Cadastro", "Seu nome completo:")
    if not nome:
        return False
    email = tela_input_texto("📝 Cadastro", "Seu e-mail:")
    if not email:
        return False
    usuario = tela_input_texto("📝 Cadastro", "Escolha um nome de usuário:")
    if not usuario:
        return False

    usuarios = carregar_json(ARQUIVO_USUARIOS)
    if usuario in usuarios:
        tela_aviso(Text(f"✗  O usuário '{usuario}' já existe.", style="red"),
                   titulo="Erro no cadastro", border="red")
        return False

    senha  = tela_input_texto("📝 Cadastro", "Escolha uma senha:", senha=True)
    if not senha:
        return False
    senha2 = tela_input_texto("📝 Cadastro", "Confirme a senha:", senha=True)
    if not senha2:
        return False
    if senha != senha2:
        tela_aviso(Text("✗  As senhas não coincidem.", style="red"),
                   titulo="Erro no cadastro", border="red")
        return False

    usuarios[usuario] = {"nome": nome, "email": email, "senha": hash_senha(senha)}
    salvar_json(ARQUIVO_USUARIOS, usuarios)
    tela_aviso_auto(
        Text(f"✔  Cadastro de '{nome}' realizado!\nFaça login para entrar.", style="green"),
        titulo="Cadastro concluído", border="green", segundos=2.0
    )
    return True
