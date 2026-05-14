
# """
# MechServe — FastAPI backend entry point
# Run from mechserve/ root: python -m uvicorn backend.main:app --reload --port 8000
# """
# import os
# from pathlib import Path

# from dotenv import load_dotenv
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import FileResponse, JSONResponse

# load_dotenv()

# from backend.api.appointments import router as appt_router, init_db
# from backend.api.token_server import router as token_router

# app = FastAPI(title="MechServe API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# @app.on_event("startup")
# def startup():
#     init_db()

# app.include_router(appt_router)
# app.include_router(token_router)

# # ── Resolve frontend directory ─────────────────────────────────────────────────
# def find_frontend() -> Path | None:
#     candidates = [
#         Path(__file__).resolve().parent.parent / "frontend",  # mechserve/frontend
#         Path(__file__).resolve().parent / "frontend",          # backend/frontend
#         Path(os.getcwd()) / "frontend",                        # cwd/frontend
#         Path(os.getcwd()).parent / "frontend",                 # parent/frontend
#     ]
#     for p in candidates:
#         if p.exists() and ((p / "customer.html").exists() or (p / "index.html").exists()):
#             print(f"[MechServe] Frontend found at: {p}")
#             return p
#     print(f"[MechServe] Frontend NOT found. Tried: {[str(c) for c in candidates]}")
#     return None

# frontend_dir = find_frontend()

# # ── Routes ────────────────────────────────────────────────────────────────────

# @app.get("/health")
# def health():
#     return {
#         "status": "ok",
#         "cwd": os.getcwd(),
#         "frontend_dir": str(frontend_dir) if frontend_dir else "NOT FOUND",
#         "frontend_exists": frontend_dir is not None,
#         "main_py_location": str(Path(__file__).resolve()),
#     }

# @app.get("/")
# def serve_customer():
#     if frontend_dir:
#         # Serve React index for customer page
#         html_file = frontend_dir / "index.html" if (frontend_dir / "index.html").exists() else frontend_dir / "customer.html"
#         return FileResponse(str(html_file))
#     return JSONResponse({"error": "Frontend not found. Check /health for details."})

# @app.get("/dashboard")
# def serve_dashboard():
#     if frontend_dir:
#         # Serve React index for dashboard (React handles routing client-side)
#         html_file = frontend_dir / "index.html" if (frontend_dir / "index.html").exists() else frontend_dir / "dashboard.html"
#         return FileResponse(str(html_file))
#     return JSONResponse({"error": "Frontend not found. Check /health for details."})

"""
MechServe — FastAPI backend entry point

Changes from original:
  1. Mounts the React build output (frontend/mechserve_frontend/build/) as /static
  2. Serves index.html for all non-API routes (SPA catch-all) so React Router
     handles /dashboard client-side
  3. Optional: auto-starts ngrok if NGROK_AUTHTOKEN + AUTO_NGROK=true in .env

Run from mechserve/ root:
    python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

from backend.api.appointments import router as appt_router, init_db
from backend.api.token_server import router as token_router

app = FastAPI(title="MechServe API")

# ── CORS — allow all origins so the ngrok URL works ───────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── DB init ───────────────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup():
    init_db()
    _maybe_start_ngrok()

# ── API routers (must be registered BEFORE the catch-all static mount) ────────
app.include_router(appt_router)
app.include_router(token_router)

# ── Locate the React production build ────────────────────────────────────────
def _find_build() -> Path | None:
    """
    Looks for the CRA/Vite build output directory.
    Tries several candidate paths relative to this file and cwd.
    """
    here = Path(__file__).resolve().parent          # mechserve/backend/
    root = here.parent                               # mechserve/

    candidates = [
        root / "frontend" / "mechserve_frontend" / "build",   # CRA default
        root / "frontend" / "mechserve_frontend" / "dist",    # Vite default
        root / "frontend" / "build",
        root / "frontend" / "dist",
        here / "frontend" / "build",
        here / "frontend" / "dist",
    ]
    for p in candidates:
        if p.is_dir() and (p / "index.html").exists():
            print(f"[MechServe] React build found at: {p}")
            return p

    print("[MechServe] WARNING: React build NOT found. Tried:")
    for p in candidates:
        print(f"            {p}")
    print("[MechServe] Run `npm run build` inside frontend/mechserve_frontend/ first.")
    return None


BUILD_DIR = _find_build()

# ── Mount React static assets (/static/js/..., /static/css/...) ──────────────
if BUILD_DIR:
    static_dir = BUILD_DIR / "static"
    if static_dir.is_dir():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static-assets")

    # Also expose public/ assets that CRA copies to build root (favicon, icons, etc.)
    # We do this by mounting the whole build dir at /assets (non-conflicting path)
    app.mount("/assets", StaticFiles(directory=str(BUILD_DIR)), name="build-assets")


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {
        "status": "ok",
        "cwd": os.getcwd(),
        "build_dir": str(BUILD_DIR) if BUILD_DIR else "NOT FOUND",
        "build_exists": BUILD_DIR is not None,
    }


# ── SPA catch-all — serve index.html for every unmatched GET ─────────────────
# This MUST be defined after all API routers and static mounts.
# React Router then takes over client-side routing (/dashboard, etc.)
@app.get("/{full_path:path}")
async def spa_fallback(full_path: str):
    if BUILD_DIR is None:
        return JSONResponse(
            {"error": "Frontend build not found. Run `npm run build` first."},
            status_code=503,
        )
    index = BUILD_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return JSONResponse({"error": "index.html missing from build."}, status_code=503)


# ── Optional: auto-start ngrok ────────────────────────────────────────────────
def _maybe_start_ngrok():
    """
    Starts ngrok automatically when both env vars are set:
        AUTO_NGROK=true
        NGROK_AUTHTOKEN=<your token>
    Prints the public URL to the console.
    """
    if os.getenv("AUTO_NGROK", "").lower() != "true":
        return
    authtoken = os.getenv("NGROK_AUTHTOKEN")
    if not authtoken:
        print("[ngrok] AUTO_NGROK=true but NGROK_AUTHTOKEN not set — skipping.")
        return
    try:
        from pyngrok import ngrok, conf
        conf.get_default().auth_token = authtoken
        tunnel = ngrok.connect(8000, "http")
        public_url = tunnel.public_url
        print("\n" + "=" * 60)
        print(f"  🌐  ngrok public URL: {public_url}")
        print(f"  Customer page : {public_url}/")
        print(f"  Dashboard     : {public_url}/dashboard")
        print(f"  Health check  : {public_url}/health")
        print("=" * 60 + "\n")
    except ImportError:
        print("[ngrok] pyngrok not installed — run: pip install pyngrok")
    except Exception as exc:
        print(f"[ngrok] Failed to start: {exc}")