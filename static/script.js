const form = document.getElementById("form-tarea");
const input = document.getElementById("input-tarea");
const lista = document.getElementById("lista-tareas");

// Carga inicial de tareas
async function cargarTareas() {
    const res = await fetch("/api/tareas");
    const tareas = await res.json();
    lista.innerHTML = "";
    tareas.forEach(renderTarea);
}

// Renderiza un <li> por tarea
function renderTarea(tarea) {
    const li = document.createElement("li");
    li.dataset.id = tarea.id;
    if (tarea.completada) li.classList.add("completada");

    const span = document.createElement("span");
    span.textContent = tarea.texto;
    span.addEventListener("click", () => toggleCompletada(tarea));

    const acciones = document.createElement("div");
    acciones.className = "acciones";

    const btnEditar = document.createElement("button");
    btnEditar.textContent = "✏️";
    btnEditar.addEventListener("click", () => editarTarea(tarea));

    const btnEliminar = document.createElement("button");
    btnEliminar.textContent = "🗑️";
    btnEliminar.addEventListener("click", () => eliminarTarea(tarea.id));

    acciones.append(btnEditar, btnEliminar);
    li.append(span, acciones);
    lista.appendChild(li);
}

// Crear tarea
form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const texto = input.value.trim();
    if (!texto) return;

    const res = await fetch("/api/tareas", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ texto })
    });

    if (res.ok) {
        input.value = "";
        cargarTareas();
    }
});

// Marcar como completada / pendiente
async function toggleCompletada(tarea) {
    await fetch(`/api/tareas/${tarea.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ completada: tarea.completada ? 0 : 1 })
    });
    cargarTareas();
}

// Editar texto de la tarea
async function editarTarea(tarea) {
    const nuevoTexto = prompt("Editar tarea:", tarea.texto);
    if (nuevoTexto === null || nuevoTexto.trim() === "") return;

    await fetch(`/api/tareas/${tarea.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ texto: nuevoTexto.trim() })
    });
    cargarTareas();
}

// Eliminar tarea
async function eliminarTarea(id) {
    if (!confirm("¿Eliminar esta tarea?")) return;
    await fetch(`/api/tareas/${id}`, { method: "DELETE" });
    cargarTareas();
}

// Inicializar
cargarTareas();