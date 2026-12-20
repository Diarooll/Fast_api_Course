from datetime import date

from fastapi import FastAPI, HTTPException

import models
from database import SessionLocal, engine
from config import TOTAL_QUADRAS
from schemas import HorarioModel, ReservaModel

app = FastAPI()
# Cria o banco e as tabelas, se ainda não existirem (não altera tabela já criada)
models.Base.metadata.create_all(bind=engine)


# Lista as reservas. Sem parâmetros traz todas; quadra e data filtram:
# /reservas?quadra=1&data=2026-12-20
@app.get('/reservas', status_code=200)
def listar(quadra: int | None = None, data: date | None = None):
    # o with fecha a sessão sozinho no final
    with SessionLocal() as db:
        consulta = db.query(models.Reservas)
        # "int | None = None" torna o filtro opcional: só filtra se vier na URL
        if quadra is not None:
            consulta = consulta.filter_by(quadra=quadra)
        if data is not None:
            consulta = consulta.filter_by(data=data)
        # all() executa o SELECT e traz os resultados
        return consulta.all()


# Busca uma reserva pelo id: /reservas/1
@app.get('/reservas/{id}', status_code=200)
def busca_por_id(id: int):
    with SessionLocal() as db:
        # Busca direto pelo id, sem percorrer todas as reservas
        reserva = db.get(models.Reservas, id)
        if reserva is None:
            raise HTTPException(404, 'Reserva não encontrada')
        return reserva


# Mostra as horas livres de cada quadra em um dia: /horarios-livres?data=2026-12-20
# Resposta: a chave é a quadra, o valor é a lista de horas livres
@app.get('/horarios-livres', status_code=200)
def horarios_livres(data: date):
    resposta = {}
    for quadra in range(1, TOTAL_QUADRAS + 1):
        livres = []
        reservas = listar(quadra, data)

        # Testa cada hora do funcionamento: 8 até 21
        for hora in range(8, 22):
            ocupada = False
            for r in reservas:
                inicio = r.horario.hour + r.horario.minute / 60
                # A hora vai de "hora" até "hora + 1". Canceladas não ocupam
                if not r.cancelada and inicio < hora + 1 and hora < inicio + r.horas:
                    ocupada = True
            if not ocupada:
                livres.append(f'{hora:02d}:00')

        resposta[quadra] = livres
    return resposta


# Cancela uma reserva sem apagar os dados
@app.patch('/reservas/{id}/cancelar', status_code=200)
def cancelar_reserva(id: int):
    with SessionLocal() as db:
        reserva = db.get(models.Reservas, id)
        if reserva is None:
            raise HTTPException(404, 'Reserva não encontrada')

        # Marca como cancelada; o commit grava e o refresh recarrega
        reserva.cancelada = True
        db.commit()
        db.refresh(reserva)
        return reserva
        


# Dá erro 409 se o horário bater com outra reserva da mesma quadra e data.
# ignorar_id: no update, a reserva não pode conflitar com ela mesma
def verificar_conflito(quadra, data, horario, horas, ignorar_id=None):
    # Converte o horário em número para comparar: 14:30 vira 14.5
    inicio = horario.hour + horario.minute / 60

    # Funcionamento das 8h às 22h: a reserva precisa terminar até as 22h
    if inicio < 8 or inicio + horas > 22:
        raise HTTPException(422, 'Funcionamento das 8h às 22h')

    # Percorre as reservas da mesma quadra e data
    for r in listar(quadra, data):
        outro = r.horario.hour + r.horario.minute / 60
        # Há conflito se cada reserva começa antes da outra terminar.
        # Reservas canceladas não bloqueiam o horário
        if not r.cancelada and r.id != ignorar_id and inicio < outro + r.horas and outro < inicio + horas:
            # 409 = conflito. O raise interrompe a função e nada é gravado
            raise HTTPException(409, 'Quadra já reservada nesse horário')


# Cria uma reserva. status_code=201 significa "criado"
@app.post('/reservas', status_code=201)
def criar_reserva(dados: ReservaModel):
    verificar_conflito(dados.quadra, dados.data, dados.horario, dados.horas)

    with SessionLocal() as db:
        # model_dump() vira um dicionário; o ** passa cada item como um campo
        reserva = models.Reservas(**dados.model_dump())
        # add prepara, commit grava, refresh busca o id gerado
        db.add(reserva)
        db.commit()
        db.refresh(reserva)
        return reserva


# Troca o horário de uma reserva. O id vai na URL: /reservas/1
@app.patch('/reservas/{id}', status_code=200)
def trocar_horario(id: int, dados: HorarioModel):
    with SessionLocal() as db:
        # Busca a reserva pelo id (None se não existir)
        reserva = db.get(models.Reservas, id)
        if reserva is None:
            raise HTTPException(404, 'Reserva não encontrada')

        verificar_conflito(reserva.quadra, reserva.data, dados.horario, reserva.horas, ignorar_id=id)

        # Altera o campo; o commit grava a mudança
        reserva.horario = dados.horario
        db.commit()
        db.refresh(reserva)
        return reserva
