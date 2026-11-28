// =====================================================================
//  Catálogo de noticias hecho con React
//  - Pide los posts a la API de Django (/noticias1/api/posts/) con fetch
//  - Búsqueda en vivo, filtro "Todos / Míos" y orden por fecha
//  - Usa las mismas clases de Bootstrap (cards, alerts, buttons)
// =====================================================================
const { useState, useEffect, useMemo } = React;

function recortar(texto, max = 150) {
  return texto.length > max ? texto.slice(0, max).trim() + '…' : texto;
}

function formatearFecha(iso) {
  return new Date(iso).toLocaleDateString('es-MX', {
    day: '2-digit', month: '2-digit', year: 'numeric',
  });
}

// ---------- Componente: una card de publicación ----------
function PostCard({ post, esAdmin }) {
  return (
    <div className="col">
      <div className="card shadow-sm h-100 card-hover">
        <div className="card-header d-flex justify-content-between align-items-center">
          <span className="badge bg-secondary">{post.autor ?? 'sin autor'}</span>
          {post.es_mio && <span className="badge bg-success">Tuyo</span>}
        </div>
        <div className="card-body">
          <h5 className="card-title">{post.titulo}</h5>
          <p className="card-text">{recortar(post.contenido)}</p>
        </div>
        <div className="card-footer bg-transparent d-flex flex-wrap gap-2 align-items-center">
          <a href={post.url_detalle} className="btn btn-primary btn-sm">Leer más</a>
          {esAdmin && (
            <>
              <a href={post.url_editar} className="btn btn-warning btn-sm">Editar</a>
              <a href={post.url_eliminar} className="btn btn-danger btn-sm">Eliminar</a>
            </>
          )}
          <small className="text-body-secondary ms-auto">{formatearFecha(post.fecha)}</small>
        </div>
      </div>
    </div>
  );
}

// ---------- Componente principal ----------
function Catalogo({ apiUrl }) {
  const [posts, setPosts] = useState([]);
  const [esAdmin, setEsAdmin] = useState(false);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [busqueda, setBusqueda] = useState('');
  const [soloMios, setSoloMios] = useState(false);
  const [masRecientes, setMasRecientes] = useState(true);

  // Se ejecuta una sola vez al cargar: pide los datos a Django
  useEffect(() => {
    fetch(apiUrl, { headers: { 'Accept': 'application/json' } })
      .then((res) => {
        if (!res.ok) throw new Error('El servidor respondió ' + res.status);
        return res.json();
      })
      .then((data) => {
        setPosts(data.posts);
        setEsAdmin(data.es_admin);
      })
      .catch((err) => setError(err.message))
      .finally(() => setCargando(false));
  }, [apiUrl]);

  // Lista filtrada: se recalcula cuando cambia la búsqueda o los filtros
  const visibles = useMemo(() => {
    const texto = busqueda.trim().toLowerCase();
    return posts
      .filter((p) => !soloMios || p.es_mio)
      .filter((p) =>
        !texto ||
        p.titulo.toLowerCase().includes(texto) ||
        p.contenido.toLowerCase().includes(texto) ||
        (p.autor ?? '').toLowerCase().includes(texto)
      )
      .sort((a, b) => masRecientes
        ? new Date(b.fecha) - new Date(a.fecha)
        : new Date(a.fecha) - new Date(b.fecha));
  }, [posts, busqueda, soloMios, masRecientes]);

  if (cargando) {
    return (
      <div className="text-center text-body-secondary py-5">
        <div className="spinner-border" role="status"></div>
        <p className="mt-2">Cargando catálogo...</p>
      </div>
    );
  }

  if (error) {
    return <div className="alert alert-danger">No se pudo cargar el catálogo: {error}</div>;
  }

  return (
    <>
      {/* ---------- Barra de búsqueda y filtros ---------- */}
      <div className="card shadow-sm mb-4">
        <div className="card-body d-flex flex-wrap gap-2 align-items-center">
          <input
            type="search"
            className="form-control flex-grow-1"
            style={{ maxWidth: '400px' }}
            placeholder="Buscar por título, contenido o autor..."
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
          />
          <div className="btn-group" role="group">
            <button
              type="button"
              className={'btn ' + (!soloMios ? 'btn-primary' : 'btn-outline-primary')}
              onClick={() => setSoloMios(false)}
            >Todos</button>
            <button
              type="button"
              className={'btn ' + (soloMios ? 'btn-primary' : 'btn-outline-primary')}
              onClick={() => setSoloMios(true)}
            >Míos</button>
          </div>
          <button
            type="button"
            className="btn btn-outline-secondary"
            onClick={() => setMasRecientes(!masRecientes)}
          >{masRecientes ? 'Más recientes primero' : 'Más antiguos primero'}</button>
          <span className="badge text-bg-light border ms-auto">
            {visibles.length} de {posts.length} publicaciones
          </span>
        </div>
      </div>

      {/* ---------- Cards ---------- */}
      {visibles.length === 0 ? (
        <div className="alert alert-secondary">
          {posts.length === 0
            ? 'Todavía no hay publicaciones.'
            : 'Ninguna publicación coincide con tu búsqueda.'}
        </div>
      ) : (
        <div className="row row-cols-1 row-cols-md-2 row-cols-lg-3 g-4">
          {visibles.map((post) => (
            <PostCard key={post.id} post={post} esAdmin={esAdmin} />
          ))}
        </div>
      )}
    </>
  );
}

// ---------- Montar React en el div del template ----------
const contenedor = document.getElementById('react-catalogo');
ReactDOM.createRoot(contenedor).render(
  <Catalogo apiUrl={contenedor.dataset.apiUrl} />
);
