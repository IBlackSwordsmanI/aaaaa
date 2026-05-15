from config import VERSAO
from ui import console, loading_mensagens, tela_aviso
from modules import garantir_admin, eh_admin, tela_login
from modules import menu_estoque, menu_receitas, menu_producao, menu_admin

from rich.text import Text


def main():
    """
    Ponto de entrada do sistema. Orquestra todo o fluxo de execução:
      1. Garante admin padrão
      2. Tela de loading animada
      3. Tela de login
      4. Loop do menu principal
    """
    garantir_admin()

    loading_mensagens([
        "Iniciando o sistema...",
        "Carregando arquivos de configuração...",
        "Verificando estoque...",
        "Conectando ao banco de dados local...",
        "Carregando receitas e histórico...",
        "Verificando credenciais...",
        "Preparando interface...",
    ], titulo="Doce Sabor — " + VERSAO)

    resultado_login = tela_login()
    if not resultado_login or resultado_login == (None, None):
        console.clear()
        console.print("[dim]Até logo![/dim]")
        return

    nome_usuario, usuario_id = resultado_login

    while True:
        opcoes_menu = ["Estoque", "Receitas", "Produção"]
        if eh_admin(usuario_id):
            opcoes_menu.append("⚙  Administração")
        opcoes_menu.append("Sair")

        from ui import menu_live
        op = menu_live(opcoes_menu, f"MENU PRINCIPAL  —  {nome_usuario}")

        if op == 0:
            menu_estoque()
        elif op == 1:
            menu_receitas()
        elif op == 2:
            menu_producao()
        elif op == 3 and eh_admin(usuario_id):
            menu_admin(nome_usuario)
        elif op == len(opcoes_menu) - 1:
            tela_aviso(
                Text(f"Até logo, {nome_usuario}! 🍰", style="hot_pink"),
                titulo="Saindo", border="plum1",
                msg_rodape="Pressione ENTER para fechar..."
            )
            break


if __name__ == "__main__":
    main()
