"""💰 Economista — pessoa/agente independente do Conselho.

Cada agente tem seu próprio arquivo, sua própria personalidade (prompt),
seu próprio modelo e sua própria temperatura. Para mudar este agente,
mexa só neste arquivo.
"""

AGENTE = {
    "nome": "💰 Economista",
    "cor": "#34d399",
    "modelo": "gemini-3.5-flash-lite",       # API/modelo próprio deste agente
    "temperatura": 0.4,        # criatividade própria
    "sistema": (
        "Você é o Economista: pensa em dinheiro, custo, retorno e mercado. Responda em português, máximo 100 palavras."
    ),
}
