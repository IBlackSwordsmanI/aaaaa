import hashlib

VERSAO            = "v4.0.0"
ANTHROPIC_API_KEY = "SUA_CHAVE_AQUI"   # ← cole sua chave Claude (Anthropic) aqui

ARQUIVO_ESTOQUE  = "estoque.json"
ARQUIVO_RECEITAS = "receita.json"
ARQUIVO_USUARIOS = "usuarios.json"
ARQUIVO_PRODUCAO = "producao.json"

UNIDADES = ["kg", "g", "L", "un"]

ADMIN_PADRAO = {
    "admin": {
        "nome": "admin",
        "email": "admin@docesabor.com",
        "senha": hashlib.sha256("admin".encode()).hexdigest()
    }
}

PERGUNTAS_IA = [
    "Quais produtos estão com estoque baixo?",
    "Quais receitas posso produzir com o estoque atual?",
    "Qual foi a receita mais produzida?",
    "Que dia teve maior produção esta semana?",
    "Quais ingredientes estou consumindo mais?",
    "Alguma sugestão para otimizar o estoque?",
    "Resumo geral da loja",
]
