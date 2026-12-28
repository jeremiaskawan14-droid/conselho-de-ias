"""Equipe do Conselho: 10 pessoas/agentes, cada um no seu arquivo.

Ordem do debate: Gerente abre, especialistas debatem, Juiz fecha.
As 3 chaves da API revezam entre eles (cada chamada usa a próxima chave),
então nenhum agente trava sozinho no limite da conta grátis.
"""
from .gerente import AGENTE as GERENTE
from .analista import AGENTE as ANALISTA
from .criador import AGENTE as CRIADOR
from .programador import AGENTE as PROGRAMADOR
from .revisor import AGENTE as REVISOR
from .testador import AGENTE as TESTADOR
from .cetico import AGENTE as CETICO
from .economista import AGENTE as ECONOMISTA
from .empreendedor import AGENTE as EMPREENDEDOR
from .juiz import AGENTE as JUIZ

AGENTES = [GERENTE, ANALISTA, CRIADOR, PROGRAMADOR, REVISOR, TESTADOR, CETICO, ECONOMISTA, EMPREENDEDOR, JUIZ]
