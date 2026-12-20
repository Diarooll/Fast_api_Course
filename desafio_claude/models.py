# Tabelas do banco: como os dados são guardados
from database import Base
from sqlalchemy import CheckConstraint, Column, Date, Integer, String, Time, Boolean


class Reservas(Base):
    # Nome da tabela no banco
    __tablename__ = 'reservas'

    # primary_key: identificador único, gerado pelo banco
    # nullable=False: campo obrigatório
    # CheckConstraint: o próprio banco recusa valores fora do intervalo
    id = Column(Integer, primary_key=True, index=True)
    quadra = Column(Integer, CheckConstraint('quadra BETWEEN 1 AND 3'), nullable=False)
    nome = Column(String, nullable=False)
    data = Column(Date, nullable=False)
    horario = Column(Time, nullable=False)
    horas = Column(Integer, CheckConstraint('horas BETWEEN 1 AND 3'), nullable=False)
    # Cancelar não apaga a linha, só marca True. Toda reserva nasce com False
    cancelada = Column(Boolean, default=False, nullable=False)
