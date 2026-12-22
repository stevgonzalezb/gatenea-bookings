# Python.Namecheap

A Django + HTMX application targeted at Namecheap shared hosting, organized as
a layered Python project per the Hammer architecture conventions.

The current scope is a foundation scaffold: a single greeting use case wired
end-to-end through every layer, with structured logging and per-request trace
IDs in place. The first real product track (Namecheap API integration) plugs
in on top of this without restructuring.

## Local Testing

```bash
make install   # one time — installs requirements.txt
make run       # starts Django dev server on http://127.0.0.1:8000/
```

Visit <http://127.0.0.1:8000/> and click the button — the HTMX request flows
through the layered stack and renders the fragment.

Other useful targets: `make help`, `make check` (Django system checks),
`make clean` (remove `__pycache__/` and `logs/`). Override host/port with
`make run PORT=8080` or pin a venv with `make run PYTHON=.venv/bin/python`.

## Layered Layout

```
src/
├── main.py                       # Container — reads env, configures every module
├── settings.py                   # Django settings (container layer)
├── urls.py                       # Route table → page routers
├── middleware/
│   └── trace_id_middleware.py    # Sets a fresh trace_id per request
├── templates/
│   └── base.html                 # Shared base layout
├── pages/
│   ├── home/
│   │   ├── home_router.py        # Django view → calls render
│   │   ├── home_render.py        # Shapes data for templates
│   │   └── home_page.html
│   └── greeting/
│       ├── greeting_router.py    # Calls greeting_request
│       ├── greeting_render.py
│       ├── greeting_fragment.html
│       └── greeting_error_fragment.html
└── libs/
    ├── utils/
    │   └── logging_util.py       # JSON-L dual-file logging, contextvar trace ID
    ├── requests/
    │   └── greeting/
    │       ├── __init__.py       # Re-exports public functions
    │       └── greeting_request.py
    ├── services/
    │   └── greeting_service.py   # Business logic
    └── connectors/
        └── exceptions.py         # ConnectorException
```

Repo root keeps `manage.py`, `passenger_wsgi.py`, and `requirements.txt`
because Namecheap's Passenger setup expects them there. Both entry points add
`src/` to `sys.path` before importing the modules. The project has no
database — Django is configured with the `dummy` backend, so there is no
`db.sqlite3` file and no migrations to run. Swap in a real backend (Postgres,
MySQL) when you add models.

## Layer Responsibilities

| Layer | Purpose | Calls down to | Cannot call |
|---|---|---|---|
| Container (`main.py`, `settings.py`) | Read env, configure every module, build WSGI app | Any `configure_*()` | Runtime request flow |
| Pages (`*_router.py`, `*_render.py`) | HTTP transport, render | Requests | Services, Connectors |
| Requests (`*_request.py`) | Use case orchestration | Services | Connectors, other Requests |
| Services (`*_service.py`) | Business logic | Connectors, same-domain Services | Other-domain Services, Requests |
| Connectors (`*_connector.py`) | External systems only | (external) | Services, Requests, Apps |

Return-value contract: `get_` returns `dict | None`, `list_` returns `list[dict]`
(never `None`), action verbs (`create_`, `update_`, `delete_`) return `bool`.
The request layer returns status dicts (`{"status": 200, "data": ...}` or
`{"status": 400|401|403|500, "error": ...}`).

## Configuration

Only `src/main.py` and `src/settings.py` read from `os.environ`.
Every other module exposes a `configure_<module>()` function that the container
calls at startup. Recognised keys are applied and info-logged; unknown keys are
warning-logged and skipped (no startup crashes from stale config).

Environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `NAMECHEAP_SECRET_KEY` | dev-only placeholder | Django secret key — **set in production** |
| `NAMECHEAP_DEBUG` | `True` | Django DEBUG — **set to `False` in production** |
| `NAMECHEAP_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host list |
| `NAMECHEAP_SERVER_NAME` | `web` | Identifier embedded in every log entry |
| `NAMECHEAP_LOG_FOLDER` | `./logs` | Where `application.log` and `unexpected_errors.log` go |
| `NAMECHEAP_LOG_BACKUP_COUNT` | `30` | Daily log rotation retention |

## Logging

Two daily-rotated JSON-L files under `NAMECHEAP_LOG_FOLDER/`:

- `application.log` — info, warnings, errors (operational events)
- `unexpected_errors.log` — uncaught exceptions with stack traces

Every entry includes `ts`, `level`, `server`, `layer`, `module`, `trace_id`,
`message`, and optional `context`. Filter by `trace_id` to see all entries
from a single request across every layer.

## Adding a New Page

1. Create `src/pages/<page>/` with `__init__.py`, `<page>_router.py`,
   `<page>_render.py`, and `<page>_page.html`
   (or `<page>_<data>_fragment.html` for HTMX fragments).
2. Add the route in `src/urls.py`.
3. If the page needs business logic, add a service under `src/libs/services/`.
4. If multiple services need to coordinate, add a request under
   `src/libs/requests/<resource>/` (re-export via its `__init__.py`).
5. If the page needs an external system, add a connector under
   `src/libs/connectors/`.

Each layer logs its own decisions; routers only log non-200 responses with
client identity.

## Deployment to Namecheap

### Step 1: Create Python Application in cPanel

1. Log into cPanel → **Setup Python App** → **Create Application**.
2. Python version: 3.8+ (3.11 recommended). Application root: `django_app`
   (or your preferred name). Leave startup file and entry point **blank**.
3. Copy the activation command shown for SSH use.

### Step 2: Upload Files

In **File Manager**, upload the contents of this repository into the
application root. The required tree is:

- `src/` (the source tree — added to `sys.path` by the entry points)
- `passenger_wsgi.py`
- `manage.py`
- `requirements.txt`

### Step 3: Install Dependencies via SSH

```bash
source /home/<user>/virtualenv/django_app/3.x/bin/activate && cd /home/<user>/django_app
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

In cPanel **Setup Python App → Environment variables**, set at minimum:

- `NAMECHEAP_SECRET_KEY` — a fresh random string (do **not** reuse the dev default)
- `NAMECHEAP_DEBUG=False`
- `NAMECHEAP_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com`
- `NAMECHEAP_LOG_FOLDER=/home/<user>/django_app/logs`

### Step 5: Restart the application from cPanel and visit your domain

If you later add models and switch from the `dummy` DB backend to a real one,
run `python manage.py migrate` before restarting.

## Roadmap

The base project is the foundation scaffold. Planned tracks:

1. **Foundation** ✓ — layered restructure, structured logging, env-driven config.
2. **Namecheap API integration** — `namecheap_*_connector`, `domain_service`,
   `dns_service`, `list_domains` / `get_domain` / `update_dns_record` use cases.
3. **Sessions & auth** — `session_service`, login flow, 400/401/403 status contract.
4. **Production hardening** — Postgres connector option, log shipping, headers.

## Troubleshooting

**500 Error in production**: confirm `NAMECHEAP_ALLOWED_HOSTS` includes your
domain and `NAMECHEAP_DEBUG=False` is set. Check `unexpected_errors.log` in the
log folder.

**Static files not loading**: run `python manage.py collectstatic` after
adding any static assets.

**Import errors**: verify Django is installed in the active virtualenv and that
`passenger_wsgi.py` is at the application root (it adds the repo root to
`sys.path` automatically).
