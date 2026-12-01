# backend/src/repositories/horarios/horario_repository.py
from datetime import date, time
from sqlalchemy.orm import Session
from models.horario import Horario
from models.trimestre import Trimestre
from models.franjas_clase import FranjaClase
from schemas.horario import HorarioCreate


def crear_horario(db: Session, datos: HorarioCreate) -> Horario:
    nuevo = Horario(
        ficha_id=datos.ficha_id,
        instructor_id=datos.instructor_id,
        salon_id=datos.salon_id,
        franja_id=datos.franja_id,
        trimestre_id=datos.trimestre_id,
        dia_semana=datos.dia_semana,
        tematica=datos.tematica,
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


def obtener_por_id(db: Session, horario_id: int) -> Horario | None:
    return db.query(Horario).filter(Horario.id == horario_id).first()


def listar_horarios(db: Session) -> list[Horario]:
    return db.query(Horario).all()


def actualizar_horario(db: Session, horario: Horario, datos: dict) -> Horario:
    for campo, valor in datos.items():
        setattr(horario, campo, valor)
    db.commit()
    db.refresh(horario)
    return horario


def eliminar_horario(db: Session, horario: Horario) -> None:
    db.delete(horario)
    db.commit()


def buscar_horario_vigente(
    db: Session,
    instructor_id: int,
    ficha_id: int,
    dia_semana: str,
    hora_actual: time,
    fecha_actual: date,
) -> Horario | None:
    return (
        db.query(Horario)
        .join(Trimestre, Horario.trimestre_id == Trimestre.id)
        .join(FranjaClase, Horario.franja_id == FranjaClase.id)
        .filter(
            Horario.instructor_id == instructor_id,
            Horario.ficha_id == ficha_id,
            Horario.dia_semana == dia_semana,
            Trimestre.fecha_inicio <= fecha_actual,
            Trimestre.fecha_fin >= fecha_actual,
            FranjaClase.hora_inicio <= hora_actual,
            FranjaClase.hora_fin >= hora_actual,
        )
        .first()
    )


def obtener_por_instructor_y_ficha(db: Session, instructor_id: int, ficha_id: int) -> Horario | None:
    """
    Busca si existe al menos un horario que asigne al instructor a la ficha específica.
    Se usa para validar permisos de registro de asistencia.
    """
    return db.query(Horario).filter(
        Horario.instructor_id == instructor_id,
        Horario.ficha_id == ficha_id
    ).first()


def listar_horarios_por_instructor(db: Session, instructor_id: int):
    """
    Devuelve todos los horarios asignados a un instructor con la información
    de ficha, salón, sede, franja y trimestre ya resuelta.
    """
    from models.ficha import Ficha
    from models.salon import Salon
    from models.sede import Sede
    from models.franjas_clase import FranjaClase
    from models.trimestre import Trimestre

    return db.query(
        Horario.id,
        Horario.dia_semana,
        Horario.tematica,
        Ficha.id.label("ficha_id"),
        Ficha.numero_ficha,
        Ficha.nombre_programa,
        Salon.nombre.label("salon_nombre"),
        Sede.nombre.label("sede_nombre"),
        FranjaClase.hora_inicio,
        FranjaClase.hora_fin,
        FranjaClase.jornada,
        Trimestre.nombre.label("trimestre_nombre"),
    ).select_from(Horario).join(
        Ficha, Horario.ficha_id == Ficha.id
    ).join(
        Salon, Horario.salon_id == Salon.id
    ).join(
        Sede, Salon.sede_id == Sede.id
    ).join(
        FranjaClase, Horario.franja_id == FranjaClase.id
    ).join(
        Trimestre, Horario.trimestre_id == Trimestre.id
    ).filter(
        Horario.instructor_id == instructor_id
    ).all()