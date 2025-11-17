"""
FastAPI Service für Docling - Dokumenten-Parsing API
Konvertiert verschiedene Dokumentformate in strukturiertes Markdown
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
import uuid
import logging
from pathlib import Path
import shutil

# Docling Import
try:
    from docling.document_converter import DocumentConverter
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.backend.pypdfium2_backend import PyPdfiumDocumentBackend
except ImportError as e:
    logging.warning(f"Docling nicht verfügbar: {e}")
    DocumentConverter = None

# Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI App
app = FastAPI(
    title="Docling API",
    description="Self-Hosted Document Parsing API mit Docling",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Konfiguration
UPLOAD_DIR = Path("/app/uploads")
OUTPUT_DIR = Path("/app/output")
MAX_FILE_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", 52428800))  # 50MB default
ALLOWED_EXTENSIONS = set(os.getenv("ALLOWED_EXTENSIONS", "pdf,docx,doc,txt,html,md").split(","))

# Verzeichnisse erstellen
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class ConversionResponse(BaseModel):
    """Response Model für Dokumenten-Konvertierung"""
    job_id: str
    status: str
    message: str
    output_file: Optional[str] = None
    markdown_preview: Optional[str] = None


class HealthResponse(BaseModel):
    """Health Check Response"""
    status: str
    docling_available: bool
    version: str


def cleanup_file(file_path: Path):
    """Entfernt temporäre Dateien nach Verarbeitung"""
    try:
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Datei gelöscht: {file_path}")
    except Exception as e:
        logger.error(f"Fehler beim Löschen von {file_path}: {e}")


def allowed_file(filename: str) -> bool:
    """Prüft ob Dateiendung erlaubt ist"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


async def process_document(
    file_path: Path,
    output_path: Path,
    job_id: str
) -> dict:
    """
    Verarbeitet ein Dokument mit Docling
    """
    try:
        if DocumentConverter is None:
            raise HTTPException(
                status_code=500,
                detail="Docling ist nicht installiert"
            )

        logger.info(f"Starte Konvertierung für Job {job_id}: {file_path}")

        # Pipeline Optionen für PDFs
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = True
        pipeline_options.do_table_structure = True

        # Docling Converter initialisieren
        converter = DocumentConverter(
            allowed_formats=[
                InputFormat.PDF,
                InputFormat.DOCX,
                InputFormat.HTML,
                InputFormat.MD,
            ],
            pipeline_options=pipeline_options,
        )

        # Dokument konvertieren
        result = converter.convert(str(file_path))

        # Als Markdown exportieren
        markdown_content = result.document.export_to_markdown()

        # Markdown speichern
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        logger.info(f"Konvertierung erfolgreich: {output_path}")

        # Preview erstellen (erste 500 Zeichen)
        preview = markdown_content[:500] + "..." if len(markdown_content) > 500 else markdown_content

        return {
            "status": "success",
            "output_file": str(output_path.name),
            "markdown_preview": preview,
            "content_length": len(markdown_content)
        }

    except Exception as e:
        logger.error(f"Fehler bei Konvertierung {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Konvertierung fehlgeschlagen: {str(e)}")


@app.get("/", response_model=dict)
async def root():
    """Root Endpoint"""
    return {
        "message": "Docling API - Document Parsing Service",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "convert": "/api/v1/convert",
            "download": "/api/v1/download/{filename}"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health Check Endpoint"""
    return HealthResponse(
        status="healthy",
        docling_available=DocumentConverter is not None,
        version="1.0.0"
    )


@app.post("/api/v1/convert", response_model=ConversionResponse)
async def convert_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Konvertiert ein hochgeladenes Dokument zu Markdown

    Unterstützte Formate: PDF, DOCX, DOC, TXT, HTML, MD
    """
    # Dateivalidierung
    if not file.filename:
        raise HTTPException(status_code=400, detail="Kein Dateiname angegeben")

    if not allowed_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Dateiformat nicht erlaubt. Erlaubt: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Job ID generieren
    job_id = str(uuid.uuid4())

    # Dateipfade erstellen
    file_extension = file.filename.rsplit('.', 1)[1].lower()
    input_filename = f"{job_id}.{file_extension}"
    output_filename = f"{job_id}.md"

    input_path = UPLOAD_DIR / input_filename
    output_path = OUTPUT_DIR / output_filename

    try:
        # Datei speichern
        with open(input_path, "wb") as buffer:
            content = await file.read()

            # Dateigröße prüfen
            if len(content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=400,
                    detail=f"Datei zu groß. Maximum: {MAX_FILE_SIZE / 1024 / 1024}MB"
                )

            buffer.write(content)

        logger.info(f"Datei gespeichert: {input_path} ({len(content)} bytes)")

        # Dokument verarbeiten
        result = await process_document(input_path, output_path, job_id)

        # Cleanup der Eingabedatei im Hintergrund
        background_tasks.add_task(cleanup_file, input_path)

        return ConversionResponse(
            job_id=job_id,
            status=result["status"],
            message="Dokument erfolgreich konvertiert",
            output_file=result["output_file"],
            markdown_preview=result.get("markdown_preview")
        )

    except HTTPException:
        # Cleanup bei Fehler
        cleanup_file(input_path)
        cleanup_file(output_path)
        raise
    except Exception as e:
        # Cleanup bei Fehler
        cleanup_file(input_path)
        cleanup_file(output_path)
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/download/{filename}")
async def download_file(filename: str):
    """
    Lädt eine konvertierte Markdown-Datei herunter
    """
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Datei nicht gefunden")

    if not file_path.suffix == '.md':
        raise HTTPException(status_code=400, detail="Nur Markdown-Dateien können heruntergeladen werden")

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='text/markdown'
    )


@app.get("/api/v1/files")
async def list_files():
    """
    Listet alle verfügbaren konvertierten Dateien auf
    """
    files = []
    for file_path in OUTPUT_DIR.glob("*.md"):
        stat = file_path.stat()
        files.append({
            "filename": file_path.name,
            "size": stat.st_size,
            "created": stat.st_ctime,
            "download_url": f"/api/v1/download/{file_path.name}"
        })

    return {"files": files, "count": len(files)}


@app.delete("/api/v1/files/{filename}")
async def delete_file(filename: str):
    """
    Löscht eine konvertierte Datei
    """
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Datei nicht gefunden")

    try:
        file_path.unlink()
        return {"message": f"Datei {filename} erfolgreich gelöscht"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fehler beim Löschen: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000)),
        log_level=os.getenv("LOG_LEVEL", "info")
    )
