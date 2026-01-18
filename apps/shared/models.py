# %%
from pydantic import BaseModel, Field
from typing import Union, Optional
from uuid import uuid4

#%%
# Base para todos os dados (Geometria comum)
class BaseOnda(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    timestamp: Optional[float] = None

# Subespaço RH
class DadoRH(BaseOnda):
    nome: str
    curriculo: str
    setor: str = "RH"

# Subespaço Financeiro
class DadoFinanceiro(BaseOnda):
    transacao_id: str
    descricao: str
    valor: float
    setor: str = "Financeiro"

# O Tipo que flui na rede
FluxoDados = Union[DadoRH, DadoFinanceiro]

# %%
