from sqlalchemy.orm import Session
from fastapi import HTTPException

from schemas.horario import HorarioCreate, HorarioUpdate
from repositories.horarios.horario_repository import (
    crear_horario, obtener_por_id, listar_horarios, actualizar_horario, eliminar_horario,
    listar_horarios_por_instructor,
)

DIAS_VALIDOS = {"lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"}
DIAS_ORDEN = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]


def crear_horario_service(db: Session, datos: HorarioCreate):
    if datos.dia_semana not in DIAS_VALIDOS:
        raise HTTPException(status_code=400, detail="Día de la semana inválido")
    return crear_horario(db, datos)


def obtener_horario_service(db: Session, horario_id: int):
    horario = obtener_por_id(db, horario_id)
    if not horario:
        raise HTTPException(status_code=404, detail="Horario no encontrado")
    return horario


def listar_horarios_service(db: Session):
    return listar_horarios(db)


def listar_horarios_instructor_service(db: Session, instructor_id: int):
    """
    Lista los horarios asignados al instructor con datos legibles para el frontend.
    """
    filas = listar_horarios_por_instructor(db, instructor_id)

    resultado = [
        {
            "id": fila.id,
            "ficha_id": fila.ficha_id,
            "ficha_numero": str(fila.numero_ficha) if fila.numero_ficha else None,
            "ficha_programa": fila.nombre_programa,
            "salon_nombre": fila.salon_nombre,
            "sede_nombre": fila.sede_nombre,
            "hora_inicio": fila.hora_inicio.strftime("%H:%M") if fila.hora_inicio else "N/A",
            "hora_fin": fila.hora_fin.strftime("%H:%M") if fila.hora_fin else "N/A",
            "jornada": fila.jornada,
            "trimestre": fila.trimestre_nombre,
            "dia_semana": fila.dia_semana,
            "tematica": fila.tematica,
        }
        for fila in filas
    ]

    resultado.sort(key=lambda h: (
        DIAS_ORDEN.index(h["dia_semana"]) if h["dia_semana"] in DIAS_ORDEN else len(DIAS_ORDEN),
        h["hora_inicio"],
    ))

    return resultado


def actualizar_horario_service(db: Session, horario_id: int, datos: HorarioUpdate):
    horario = obtener_horario_service(db, horario_id)
    datos_dict = datos.model_dump(exclude_unset=True)
    return actualizar_horario(db, horario, datos_dict)


def eliminar_horario_service(db: Session, horario_id: int):
    horario = obtener_horario_service(db, horario_id)
    eliminar_horario(db, horario)