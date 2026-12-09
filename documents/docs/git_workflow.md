# Trabajo en equipo con Git y GitHub

Este documento describe en detalle cómo hemos trabajado en equipo con Git y GitHub: la configuración del repositorio, las ramas, los commits, las pull requests, la revisión, la resolución de conflictos y la relación con el despliegue en Render. Al final se incluye el registro de ramas y pull requests del proyecto.

**Índice**

1. [Conceptos básicos](#1-conceptos-básicos)
2. [Configuración del repositorio](#2-configuración-del-repositorio)
3. [Estrategia de ramas](#3-estrategia-de-ramas)
4. [Reparto del trabajo](#4-reparto-del-trabajo)
5. [Ciclo de trabajo de cada integrante](#5-ciclo-de-trabajo-de-cada-integrante)
6. [Cómo escribimos los commits](#6-cómo-escribimos-los-commits)
7. [Pull requests](#7-pull-requests)
8. [Revisión de código](#8-revisión-de-código)
9. [Mantener la rama al día y resolver conflictos](#9-mantener-la-rama-al-día-y-resolver-conflictos)
10. [Qué no se sube al repositorio](#10-qué-no-se-sube-al-repositorio)
11. [Relación con el despliegue](#11-relación-con-el-despliegue)
12. [Registro de ramas y pull requests](#12-registro-de-ramas-y-pull-requests)
13. [Chuleta de comandos](#13-chuleta-de-comandos)

---

## 1. Conceptos básicos

| Concepto | Qué es | Cómo lo usamos |
|---|---|---|
| **Repositorio** | Carpeta del proyecto con todo su historial | Uno en GitHub, `Proyecto_Productivizacion`, compartido por todo el equipo |
| **Commit** | Una "foto" de los cambios, con un mensaje que explica qué se hizo | Pequeños y frecuentes, con un mensaje claro |
| **Rama (branch)** | Línea de trabajo independiente | Cada parte del proyecto se hace en su rama; nadie trabaja directamente en `main` |
| **`main`** | Rama principal | Contiene la versión que funciona y la que despliega Render |
| **Push / Pull** | Subir commits a GitHub / bajar los de los demás | `git push` al terminar un bloque de trabajo; `git pull` antes de empezar |
| **Pull request (PR)** | Petición para unir una rama a `main` | Todo lo que entra en `main` pasa por una PR revisada |
| **Merge** | Unir los cambios de una rama en otra | Lo hace GitHub al aprobar la PR |
| **Conflicto** | Dos ramas cambian las mismas líneas | Se resuelve a mano antes de fusionar |

## 2. Configuración del repositorio

### 2.1. Creación

Un integrante creó el repositorio en GitHub:

1. **New repository** → nombre `Proyecto_Productivizacion` → descripción "Proyecto de productivización para el bootcamp en Data Science".
2. Visibilidad **Public**, para que el profesor y Render puedan acceder.
3. **Add a README file** y **Add .gitignore → Python**.
4. **Create repository**.

### 2.2. Colaboradores

En **Settings → Collaborators → Add people** se invitó al resto del equipo por su usuario de GitHub. Cada integrante aceptó la invitación desde el correo o desde <https://github.com/notifications>.

### 2.3. Clonado

Cada integrante descargó el repositorio una vez:

```bash
git clone https://github.com/<USUARIO>/Proyecto_Productivizacion.git
cd Proyecto_Productivizacion
git config user.name "Nombre Apellido"
git config user.email "correo-de-github@ejemplo.com"
```

El correo debe ser el de la cuenta de GitHub para que los commits aparezcan asociados al perfil.

### 2.4. Protección de `main` (recomendado)

En **Settings → Branches → Add branch protection rule** (o **Rules → Rulesets**) para la rama `main`:

- **Require a pull request before merging**.
- **Require approvals: 1**.

Así nadie puede subir cambios directamente a `main` sin revisión.

## 3. Estrategia de ramas

Usamos un flujo sencillo tipo **GitHub Flow**: una rama principal estable y una rama por cada parte del trabajo.

```
main     ●────────────●──────────────●──────────────●──────────────●────►  Render despliega main
          \          /│\            /│\            /│\            /
modelo     ●──●──●──┘ │ \          / │ \          / │ \          /
                      │  ●──●──●──┘  │  ●──●──●──┘  │  ●──●──●──┘
                      │   isaias     │   render     │   tests
                      │ (backend +   │  (Dan)       │  (Iván)
                      │  frontend)   │              │
```

Reglas:

1. `main` siempre funciona.
2. Cada rama se crea **desde `main` actualizada**.
3. Una rama por persona o por parte, con un nombre corto y en minúsculas.
4. Cuando una rama se fusiona, se puede borrar; si hay que seguir trabajando, se crea otra nueva desde `main`.

## 4. Reparto del trabajo

> Los nombres de las ramas, salvo `main` e `isaias`, son orientativos: sustituirlos por los del repositorio.

| Rama | Responsable | Contenido | Depende de |
|---|---|---|---|
| `modelo` | `<Nombre Apellido>` | Notebook de limpieza y entrenamiento, comparación de modelos, `artvalue_model.joblib` | — |
| `isaias` | Isaías `<Apellido>` | `backend/` (Flask: `app.py`, `routes.py`, `prediction.py`) y `front/streamlit_app.py` | Modelo exportado |
| `render` | Dan `<Apellido>` | `requirements.txt` y configuración del servicio en Render | Backend |
| `tests` | Iván `<Apellido>` | `tests/` (pytest y notebook), `docs/` y `README.md` | Backend |

Para poder trabajar en paralelo se acordó primero el **contrato de la API**: la ruta `POST /predict`, los nombres exactos de las seis variables (`ARTIST`, `TECHNIQUE`, `SIGNATURE`, `CONDITION`, `TOTAL DIMENSIONS`, `YEAR`), sus tipos y rangos, y el formato de respuesta. Con eso, el backend, el frontend y los tests se pudieron escribir a la vez.

Como cada rama toca sobre todo su propia carpeta (`backend/`, `front/`, `tests/`, `docs/`), casi no hay conflictos.

## 5. Ciclo de trabajo de cada integrante

Ejemplo con la rama de tests y documentación.

### Paso 1. Actualizar `main` en local

```bash
git checkout main
git pull origin main
```

### Paso 2. Crear la rama

```bash
git checkout -b tests
```

Para ver en qué rama estás (la activa lleva `*`):

```bash
git branch
```

### Paso 3. Trabajar y hacer commits pequeños

Después de cada bloque de trabajo con sentido propio:

```bash
git status
git diff
git add tests/conftest.py tests/test_health.py
git commit -m "Añadir tests de /health"
```

- `git status` muestra qué archivos han cambiado.
- `git diff` muestra qué líneas han cambiado.
- `git add <archivo>` prepara los archivos para el commit. Se añaden por nombre para no subir por error `.venv/`, `__pycache__/` o `.DS_Store`.

Secuencia de commits de esta rama:

```bash
git commit -m "Añadir conftest con la app y el cliente de pruebas"
git commit -m "Añadir tests de /health"
git commit -m "Añadir tests de /predict: casos válidos y límites de rango"
git commit -m "Añadir tests de /predict: campos, tipos y rangos incorrectos"
git commit -m "Añadir tests con obras reales y peticiones del frontend"
git commit -m "Añadir notebook de tests con funciones de apoyo"
git commit -m "Añadir guía de instalación y despliegue"
git commit -m "Añadir ejemplos de peticiones y documentación técnica"
git commit -m "Añadir documento de trabajo con Git y README"
```

### Paso 4. Subir la rama a GitHub

La primera vez:

```bash
git push -u origin tests
```

`-u` enlaza la rama local con la de GitHub; las siguientes veces basta con:

```bash
git push
```

### Paso 5. Abrir la pull request

Ver la sección [7](#7-pull-requests).

### Paso 6. Atender la revisión

Si el revisor pide cambios, se hacen en la misma rama y se suben con `git push`. La PR se actualiza sola:

```bash
git add tests/ayuda_notebook.py
git commit -m "Buscar backend/app.py subiendo carpetas"
git push
```

### Paso 7. Después del merge

```bash
git checkout main
git pull origin main
git branch -d tests
```

## 6. Cómo escribimos los commits

```
<verbo en infinitivo> + <qué cambia>
```

| Bien | Mal |
|---|---|
| `Añadir ruta POST /predict` | `cambios` |
| `Validar rangos de las variables en /predict` | `arreglos` |
| `Corregir el nombre de TOTAL DIMENSIONS en Streamlit` | `fix` |
| `Añadir tests de tipos incorrectos` | `tests` |
| `Exportar modelo CatBoost entrenado` | `subo el modelo` |

Buenas prácticas:

- **Un commit = un cambio lógico.** Si el mensaje necesita "y", probablemente son dos commits.
- **El mensaje explica qué cambia**, de forma que se entienda sin abrir el código.
- **Antes de abrir una PR se ejecutan los tests** (`python -m pytest`).

## 7. Pull requests

### 7.1. Crear la PR en GitHub

1. Tras el `git push`, GitHub muestra el aviso **"tests had recent pushes"** con el botón **Compare & pull request**. También se puede ir a **Pull requests → New pull request**.
2. Comprobar arriba: **base: `main`** ← **compare: `tests`**.
3. **Título** claro: `Tests de la API y documentación`.
4. **Descripción**:

   ```markdown
   ## Qué incluye
   - 88 tests con pytest para /health y /predict
   - Notebook tests/test_api.ipynb con las mismas pruebas
   - docs/: instalación, ejemplos, documentación técnica y flujo de Git
   - README del proyecto

   ## Cómo probarlo
   python -m pytest -v

   ## Checklist
   - [x] Los tests se ejecutan en local
   - [x] No se suben .venv, __pycache__ ni .DS_Store
   - [x] Sin datos privados
   ```

5. En **Reviewers** (columna derecha), asignar a un compañero.
6. **Create pull request**.

### 7.2. Desde la terminal (alternativa)

Con [GitHub CLI](https://cli.github.com/) (la primera vez, `gh auth login`):

```bash
gh pr create --base main --head tests --title "Tests de la API y documentación" --body "Tests con pytest, notebook de pruebas y documentación. Probar con: python -m pytest -v"
```

### 7.3. Fusionar

Con la aprobación y sin conflictos: **Merge pull request** → **Confirm merge**, y después **Delete branch** si la rama ya no se va a usar.

### 7.4. Orden de fusión

1. `modelo`: el modelo es la base de todo.
2. `isaias`: la API que usa el modelo y el frontend que usa la API.
3. `render`: la configuración del despliegue, una vez que la API arranca.
4. `tests`: los tests se ejecutan contra el backend ya fusionado y la documentación recoge la URL final.

## 8. Revisión de código

El revisor:

1. Abre la pestaña **Files changed** de la PR y lee los cambios.
2. Comenta líneas concretas con el **+** azul que aparece junto a cada línea.
3. Prueba la rama en su ordenador:

   ```bash
   git fetch origin
   git checkout tests
   python -m pytest -v
   ```

4. Termina con **Review changes**:
   - **Comment**: dudas o sugerencias.
   - **Request changes**: hay algo que corregir antes de fusionar.
   - **Approve**: se puede fusionar.

Qué revisamos: que funcione, que respete los nombres y rangos acordados de las variables, que no se suban archivos innecesarios ni datos privados y que el código y los mensajes se entiendan.

**Ejemplo real de algo que detecta una revisión con tests:** el test `test_modelo_se_carga_al_iniciar_la_app` comprueba que el modelo se carga al arrancar la app, como pide el enunciado. En la rama `isaias` el modelo se cargaba en la primera petición a `/predict`; la corrección es llamar a `cargar_modelo()` en `backend/app.py`.

## 9. Mantener la rama al día y resolver conflictos

Mientras una rama está abierta, otros compañeros fusionan cambios en `main`. Para traerlos a tu rama:

```bash
git checkout tests
git fetch origin
git merge origin/main
```

Si dos ramas cambiaron las mismas líneas (por ejemplo, `requirements.txt` o `README.md`), Git avisa:

```
CONFLICT (content): Merge conflict in requirements.txt
Automatic merge failed; fix conflicts and then commit the result.
```

El archivo queda marcado así:

```text
<<<<<<< HEAD
pytest==9.2.0
=======
gunicorn==27.0.1
>>>>>>> origin/main
```

- Entre `<<<<<<< HEAD` y `=======`: lo que hay en tu rama.
- Entre `=======` y `>>>>>>>`: lo que viene de `main`.

Se edita el archivo dejando el resultado correcto (aquí, las dos líneas), se borran las marcas y se termina el merge:

```bash
git add requirements.txt
git commit -m "Resolver conflicto con main en requirements.txt"
git push
```

También se pueden resolver con el botón **Resolve conflicts** de la PR en GitHub o en VS Code, que muestra los botones *Accept Current*, *Accept Incoming* y *Accept Both*.

Para evitarlos: ramas cortas, `git pull` frecuente, cada uno en sus carpetas y avisar antes de tocar archivos compartidos (`requirements.txt`, `README.md`).

## 10. Qué no se sube al repositorio

`.gitignore`:

```gitignore
# Entorno virtual y cachés de Python
.venv/
venv/
__pycache__/
*.pyc
.pytest_cache/

# Jupyter
.ipynb_checkpoints/

# Sistema operativo y editores
.DS_Store
Thumbs.db
.vscode/
.idea/

# Secretos
.env
```

Si algo se subió antes de añadirlo a `.gitignore` (por ejemplo, las carpetas `__pycache__` de `backend/`), hay que quitarlo del seguimiento sin borrarlo del disco:

```bash
git rm -r --cached backend/__pycache__
git commit -m "Dejar de versionar __pycache__"
```

El modelo `artvalue_model.joblib` (339 KiB) **sí** se sube: Render lo necesita para arrancar y es pequeño. Los datos son públicos (licencia ODbL) y no contienen información personal.

## 11. Relación con el despliegue

Render está conectado al repositorio y vigila `main` con **Auto-Deploy**:

```
PR aprobada ──► merge en main ──► Render detecta el commit ──► build ──► deploy ──► URL pública actualizada
```

Por eso a `main` solo llega código revisado y con los tests pasando: cada merge acaba en la URL pública en pocos minutos.

## 12. Registro de ramas y pull requests

> **Completar con los datos reales antes de entregar.** Los enlaces están en **Pull requests → Closed** del repositorio.

| PR | Rama | Autor | Revisor | Contenido | Estado |
|---|---|---|---|---|---|
| #`<n>` | `modelo` | `<Nombre Apellido>` | `<revisor>` | Notebook, comparación de modelos, `artvalue_model.joblib` | Merged |
| #`<n>` | `isaias` | Isaías `<Apellido>` | `<revisor>` | Backend Flask y frontend Streamlit | Merged |
| #`<n>` | `render` | Dan `<Apellido>` | `<revisor>` | `requirements.txt` y despliegue en Render | Merged |
| #`<n>` | `tests` | Iván `<Apellido>` | `<revisor>` | Tests, notebook de pruebas y documentación | Merged |

Comandos para sacar las evidencias del historial real:

```bash
# Grafo con todas las ramas
git log --graph --oneline --decorate --all

# Número de commits por integrante
git shortlog -sn --all

# Ramas locales y remotas
git branch -a

# Pull requests (requiere GitHub CLI)
gh pr list --state all
```

**Capturas recomendadas para la entrega:**

1. **Insights → Network** del repositorio (grafo de ramas).
2. **Pull requests → Closed** con la lista de PR.
3. Una PR abierta con descripción, revisor y aprobación.
4. **Files changed** con un comentario de revisión.
5. Panel de Render mostrando el despliegue automático tras un merge.

## 13. Chuleta de comandos

| Acción | Comando |
|---|---|
| Clonar | `git clone <url>` |
| Ver estado | `git status` |
| Actualizar `main` | `git checkout main` y `git pull origin main` |
| Crear rama | `git checkout -b nombre-rama` |
| Cambiar de rama | `git checkout nombre-rama` |
| Ver ramas | `git branch -a` |
| Preparar cambios | `git add <archivo>` |
| Commit | `git commit -m "Añadir ..."` |
| Subir rama nueva | `git push -u origin nombre-rama` |
| Subir cambios | `git push` |
| Traer `main` a mi rama | `git fetch origin` y `git merge origin/main` |
| Ver historial | `git log --oneline --graph --all` |
| Descartar cambios de un archivo | `git restore <archivo>` |
| Quitar un archivo del área de preparación | `git restore --staged <archivo>` |
| Borrar rama local fusionada | `git branch -d nombre-rama` |
| Crear PR desde la terminal | `gh pr create --base main` |
