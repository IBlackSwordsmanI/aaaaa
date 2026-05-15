import time
import difflib
import winsound
import keyboard


def beep(tipo='ok'):
    """
    Emite um bipe sonoro usando winsound.
        'ok'    → bipe agudo curto  (1200 Hz, 80 ms)
        'erro'  → bipe grave longo  (400 Hz, 150 ms)
        'click' → bipe médio curto  (900 Hz, 40 ms)
    """
    if tipo == 'ok':
        winsound.Beep(1200, 80)
    elif tipo == 'erro':
        winsound.Beep(400, 150)
    elif tipo == 'click':
        winsound.Beep(900, 40)


def aguardar_tecla(*aceitas):
    """
    Bloqueia a execução até o usuário pressionar uma tecla específica.
    Se nenhuma tecla for passada, qualquer tecla encerra a espera.
    """
    time.sleep(0.12)
    while True:
        ev = keyboard.read_event(suppress=True)
        if ev.event_type == keyboard.KEY_DOWN:
            if not aceitas or ev.name in aceitas:
                return ev.name


def ler_texto_interativo(live, build_ui, senha=False, sugestoes=None):
    """
    Loop de leitura de texto caractere por caractere, com autocomplete em tempo real.
    Teclas: ENTER confirma, TAB aceita sugestão, ESC cancela, BACKSPACE apaga.
    """
    texto = ""
    sugestao_atual = ""
    time.sleep(0.12)
    while True:
        if sugestoes and texto:
            matches = difflib.get_close_matches(
                texto.lower(), [s.lower() for s in sugestoes], n=1, cutoff=0.3
            )
            prefixo_match = next(
                (s for s in sugestoes if s.lower().startswith(texto.lower()) and s.lower() != texto.lower()),
                None
            )
            if prefixo_match:
                sugestao_atual = prefixo_match
            elif matches:
                match_nome = next((s for s in sugestoes if s.lower() == matches[0]), None)
                sugestao_atual = match_nome if match_nome and match_nome.lower() != texto.lower() else ""
            else:
                sugestao_atual = ""
        else:
            sugestao_atual = ""

        exibido = ("*" * len(texto) if senha else texto) + "█"
        live.update(build_ui(exibido, sugestao_atual))
        ev = keyboard.read_event(suppress=True)
        if ev.event_type != keyboard.KEY_DOWN:
            continue
        n = ev.name
        if n == "enter":
            if texto.strip():
                return texto.strip()
        elif n == "tab" and sugestao_atual:
            texto = sugestao_atual
            sugestao_atual = ""
        elif n == "esc":
            return ""
        elif n == "backspace":
            texto = texto[:-1]
        elif n == "space":
            texto += " "
        elif len(n) == 1:
            texto += n


def ler_numero_interativo(live, build_ui):
    """
    Loop de leitura de número flutuante caractere por caractere.
    Aceita dígitos, ponto e vírgula (vírgula convertida para ponto).
    """
    texto = ""
    time.sleep(0.12)
    while True:
        live.update(build_ui(texto + "█"))
        ev = keyboard.read_event(suppress=True)
        if ev.event_type != keyboard.KEY_DOWN:
            continue
        n = ev.name
        if n == "enter":
            if texto.strip():
                try:
                    return float(texto.strip().replace(",", "."))
                except ValueError:
                    texto = ""
        elif n == "backspace":
            texto = texto[:-1]
        elif n in "0123456789.,":
            texto += n
