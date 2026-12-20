from datetime import date, time

from pydantic import BaseModel, Field


# Formato dos dados que a API recebe no POST.
# Não tem id, porque quem gera é o banco
class ReservaModel(BaseModel):
    # ge = maior ou igual, le = menor ou igual
    quadra: int = Field(ge=1, le=3)
    nome: str
    data: date
    horario: time
    horas: int = Field(ge=1, le=3)


# Dados do PATCH: só o novo horário
class HorarioModel(BaseModel):
    horario: time
