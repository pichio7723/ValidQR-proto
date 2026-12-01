// web/src/pages/dashboard/MisHorarios.jsx
import { useEffect, useState } from 'react';
import api from '../../services/api';

const DIAS = {
  lunes: 'Lunes',
  martes: 'Martes',
  miercoles: 'Miércoles',
  jueves: 'Jueves',
  viernes: 'Viernes',
  sabado: 'Sábado',
  domingo: 'Domingo',
};

export default function MisHorarios() {
  const [horarios, setHorarios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchHorarios = async () => {
      try {
        const timestamp = Date.now();
        const response = await api.get(`/horarios/instructor?t=${timestamp}`);
        setHorarios(response.data || []);
      } catch (err) {
        console.error('Error al cargar horarios:', err);
        setError('No se pudieron cargar tus horarios.');
      } finally {
        setLoading(false);
      }
    };

    fetchHorarios();
  }, []);

  if (loading) {
    return <p className="horarios-estado">Cargando horarios...</p>;
  }

  if (error) {
    return <p className="horarios-estado horarios-error">{error}</p>;
  }

  if (horarios.length === 0) {
    return (
      <div className="placeholder-section">
        <h2>Mis Horarios</h2>
        <p>Aún no tienes horarios asignados.</p>
      </div>
    );
  }

  return (
    <div className="mis-horarios">
      <div className="content-header">
        <h1 className="page-title">Mis Horarios</h1>
        <p className="page-subtitle">
          Estos son los horarios de clase que tienes asignados.
        </p>
      </div>

      <div className="horarios-grid">
        {horarios.map((horario) => (
          <div key={horario.id} className="horario-card">
            <div className="horario-card-header">
              <span className={`horario-dia dia-${horario.dia_semana}`}>
                {DIAS[horario.dia_semana] || horario.dia_semana}
              </span>
              <span className="horario-jornada">{horario.jornada}</span>
            </div>

            <h3 className="horario-ficha">
              {horario.ficha_numero} — {horario.ficha_programa}
            </h3>

            <div className="horario-hora">
              🕐 {horario.hora_inicio} - {horario.hora_fin}
            </div>

            <div className="horario-detalle">
              <div className="horario-row">
                <span className="horario-label">Salón</span>
                <span className="horario-value">{horario.salon_nombre}</span>
              </div>
              <div className="horario-row">
                <span className="horario-label">Sede</span>
                <span className="horario-value">{horario.sede_nombre}</span>
              </div>
              <div className="horario-row">
                <span className="horario-label">Trimestre</span>
                <span className="horario-value">{horario.trimestre}</span>
              </div>
              {horario.tematica && (
                <div className="horario-row">
                  <span className="horario-label">Temática</span>
                  <span className="horario-value">{horario.tematica}</span>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
