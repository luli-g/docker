# Docling Self-Hosted Stack

🚀 **Komplettes Self-Hosted Setup für Dokumenten-Parsing mit Docling, n8n Workflow-Automatisierung, FastAPI und Kong API Gateway**

## 📋 Inhaltsverzeichnis

- [Überblick](#überblick)
- [Komponenten](#komponenten)
- [Voraussetzungen](#voraussetzungen)
- [Installation](#installation)
- [Konfiguration](#konfiguration)
- [Services starten](#services-starten)
- [Verwendung](#verwendung)
- [n8n Workflows](#n8n-workflows)
- [API Dokumentation](#api-dokumentation)
- [Kong API Gateway](#kong-api-gateway)
- [Troubleshooting](#troubleshooting)
- [Produktion](#produktion)

---

## 🎯 Überblick

Dieses Setup bietet eine vollständige, selbst gehostete Lösung für:

- **Dokumenten-Parsing**: Konvertierung von PDFs, DOCX und anderen Formaten zu strukturiertem Markdown mit Docling
- **Workflow-Automatisierung**: Automatisierung von Dokumenten-Workflows mit n8n
- **API Gateway**: Zentrale API-Verwaltung, Rate Limiting und Routing mit Kong
- **FastAPI Backend**: Hochperformante REST API für Docling

### Architektur

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│     Kong API Gateway            │
│  (Port 8080)                    │
│  - Rate Limiting                │
│  - CORS                         │
│  - Routing                      │
└────────┬────────────────────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌─────────┐ ┌──────────────┐
│  n8n    │ │ Docling API  │
│ (5678)  │ │   (8000)     │
└────┬────┘ └──────┬───────┘
     │             │
     ▼             ▼
┌──────────────────────────┐
│   PostgreSQL Datenbank   │
└──────────────────────────┘
```

---

## 🧩 Komponenten

### 1. **Docling FastAPI**
- Dokumenten-Parsing Service
- Konvertiert PDFs, DOCX, HTML, Markdown zu strukturiertem Markdown
- OCR-Unterstützung für gescannte Dokumente
- REST API mit OpenAPI Dokumentation

### 2. **n8n**
- Workflow-Automatisierungsplattform
- Visuelle Workflow-Erstellung
- Hunderte von Integrationen
- Webhook-Unterstützung

### 3. **Kong Gateway**
- Enterprise API Gateway
- Rate Limiting
- CORS Management
- Request/Response Transformation
- Monitoring und Analytics

### 4. **PostgreSQL**
- Persistente Datenbank für n8n
- Datenbank für Kong Konfiguration

### 5. **Konga** (Optional)
- Web-basiertes Admin UI für Kong
- Service- und Route-Management
- Plugin-Konfiguration

---

## ✅ Voraussetzungen

- **Docker** >= 20.10
- **Docker Compose** >= 2.0
- **Mindestens 4GB RAM**
- **10GB freier Festplattenspeicher**

### Docker Installation

Falls Docker noch nicht installiert ist:

```bash
chmod +x install-docker.sh
./install-docker.sh
```

Nach der Installation neu anmelden oder System neustarten.

---

## 🚀 Installation

### Schritt 1: Repository klonen

```bash
git clone <repository-url>
cd docker
```

### Schritt 2: Umgebungsvariablen konfigurieren

Erstelle eine `.env` Datei aus der Vorlage:

```bash
cp .env.example .env
```

**Wichtig**: Bearbeite die `.env` Datei und ändere alle Passwörter!

```bash
nano .env
```

Mindestens folgende Werte ändern:
- `POSTGRES_PASSWORD`
- `N8N_PASSWORD`
- `KONG_DB_PASSWORD`

### Schritt 3: Services starten

```bash
docker-compose up -d
```

Der erste Start kann einige Minuten dauern, da Docker Images heruntergeladen und gebaut werden.

### Schritt 4: Kong konfigurieren

Nach dem Start der Services, konfiguriere Kong:

```bash
./kong-config.sh
```

---

## ⚙️ Konfiguration

### Umgebungsvariablen

Alle wichtigen Einstellungen in der `.env` Datei:

```env
# PostgreSQL
POSTGRES_PASSWORD=dein_sicheres_passwort

# n8n
N8N_USER=admin
N8N_PASSWORD=dein_n8n_passwort
N8N_PORT=5678

# Docling API
DOCLING_PORT=8000
MAX_UPLOAD_SIZE=52428800  # 50MB
ALLOWED_EXTENSIONS=pdf,docx,doc,txt,html,md

# Kong
KONG_PROXY_PORT=8080
KONG_ADMIN_PORT=8001
```

### Ports

Standardmäßig verwendete Ports:

| Service | Port | Beschreibung |
|---------|------|--------------|
| Kong Proxy | 8080 | Haupteingang für API-Anfragen |
| Kong Admin | 8001 | Kong Admin API |
| Kong GUI | 8002 | Kong Manager UI |
| Konga | 1337 | Konga Admin UI |
| n8n | 5678 | n8n Web Interface (intern) |
| Docling API | 8000 | FastAPI Service (intern) |

---

## 🏃 Services starten

### Alle Services starten

```bash
docker-compose up -d
```

### Services Status prüfen

```bash
docker-compose ps
```

### Logs anzeigen

```bash
# Alle Services
docker-compose logs -f

# Einzelner Service
docker-compose logs -f docling-api
docker-compose logs -f n8n
docker-compose logs -f kong
```

### Services stoppen

```bash
docker-compose down
```

### Services neu starten

```bash
docker-compose restart
```

---

## 📖 Verwendung

### Zugriff auf die Services

Nach erfolgreichem Start sind folgende UIs verfügbar:

- **n8n**: http://localhost:5678
  - Username: `admin` (konfigurierbar in `.env`)
  - Password: Wie in `.env` gesetzt

- **Konga (Kong Admin)**: http://localhost:1337
  - Beim ersten Start Account erstellen
  - Kong Admin URL: `http://kong:8001`

- **Kong Admin API**: http://localhost:8001

- **Docling API Docs**: http://localhost:8000/docs

### Docling API über Kong verwenden

Alle API-Anfragen laufen über Kong (Port 8080):

#### 1. Health Check

```bash
curl http://localhost:8080/docling/health
```

#### 2. Dokument hochladen und konvertieren

```bash
curl -X POST http://localhost:8080/docling/api/v1/convert \
  -F "file=@/pfad/zu/dokument.pdf" \
  -H "Accept: application/json"
```

Antwort:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "success",
  "message": "Dokument erfolgreich konvertiert",
  "output_file": "550e8400-e29b-41d4-a716-446655440000.md",
  "markdown_preview": "# Dokumenttitel\n\nDies ist der Anfang..."
}
```

#### 3. Konvertiertes Dokument herunterladen

```bash
curl -O http://localhost:8080/docling/api/v1/download/550e8400-e29b-41d4-a716-446655440000.md
```

#### 4. Alle Dateien auflisten

```bash
curl http://localhost:8080/docling/api/v1/files
```

#### 5. Datei löschen

```bash
curl -X DELETE http://localhost:8080/docling/api/v1/files/550e8400-e29b-41d4-a716-446655440000.md
```

---

## 🔄 n8n Workflows

### Beispiel-Workflow importieren

1. Öffne n8n: http://localhost:5678
2. Gehe zu **Workflows** → **Import from File**
3. Wähle `n8n-workflows/docling-pdf-converter.json`

### Eigenen Workflow erstellen

Der Beispiel-Workflow zeigt:

1. **Webhook Trigger**: Empfängt PDF-Dateien
2. **HTTP Request**: Sendet an Docling API
3. **If Node**: Prüft Erfolg
4. **Download**: Lädt konvertiertes Markdown herunter
5. **Response**: Gibt Ergebnis zurück

### Workflow-Beispiel verwenden

Nach Import des Workflows:

1. Aktiviere den Workflow in n8n
2. Kopiere die Webhook-URL
3. Sende ein Dokument:

```bash
curl -X POST <webhook-url> \
  -F "file=@dokument.pdf"
```

---

## 📚 API Dokumentation

### Docling FastAPI Endpoints

Vollständige API-Dokumentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

#### Hauptendpoints

| Methode | Endpoint | Beschreibung |
|---------|----------|--------------|
| GET | `/health` | Health Check |
| POST | `/api/v1/convert` | Dokument hochladen & konvertieren |
| GET | `/api/v1/download/{filename}` | Markdown-Datei herunterladen |
| GET | `/api/v1/files` | Alle konvertierten Dateien auflisten |
| DELETE | `/api/v1/files/{filename}` | Datei löschen |

#### Unterstützte Dateiformate

- PDF (.pdf)
- Microsoft Word (.docx, .doc)
- HTML (.html)
- Markdown (.md)
- Text (.txt)

#### Limits

- **Maximale Dateigröße**: 50MB (konfigurierbar)
- **Rate Limit**: 100 Anfragen/Minute (über Kong)
- **Timeout**: 60 Sekunden

---

## 🛡️ Kong API Gateway

### Kong Admin API verwenden

#### Services auflisten

```bash
curl http://localhost:8001/services
```

#### Routes auflisten

```bash
curl http://localhost:8001/routes
```

#### Plugins auflisten

```bash
curl http://localhost:8001/plugins
```

### Zusätzliche Plugins konfigurieren

#### API Key Authentication hinzufügen

```bash
curl -X POST http://localhost:8001/services/docling-api/plugins \
  -d "name=key-auth"
```

#### Consumer mit API Key erstellen

```bash
# Consumer erstellen
curl -X POST http://localhost:8001/consumers \
  -d "username=api-user"

# API Key erstellen
curl -X POST http://localhost:8001/consumers/api-user/key-auth \
  -d "key=mein-geheimer-api-key"
```

Dann API mit Key verwenden:

```bash
curl http://localhost:8080/docling/health \
  -H "apikey: mein-geheimer-api-key"
```

### Rate Limiting anpassen

```bash
curl -X PATCH http://localhost:8001/plugins/{plugin-id} \
  -d "config.minute=200"
```

---

## 🔧 Troubleshooting

### Services starten nicht

**Problem**: Container startet nicht oder stürzt ab

**Lösung**:
```bash
# Logs prüfen
docker-compose logs <service-name>

# Services neu bauen
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Kong konfiguriert sich nicht

**Problem**: Kong Services/Routes werden nicht erstellt

**Lösung**:
```bash
# Warte bis Kong vollständig gestartet ist
docker-compose logs -f kong

# Führe Konfigurationsskript erneut aus
./kong-config.sh
```

### Docling API Fehler

**Problem**: Konvertierung schlägt fehl

**Lösung**:
```bash
# Logs prüfen
docker-compose logs -f docling-api

# Container neu starten
docker-compose restart docling-api
```

### Datenbankverbindung fehlgeschlagen

**Problem**: n8n kann nicht auf PostgreSQL zugreifen

**Lösung**:
```bash
# PostgreSQL Status prüfen
docker-compose ps postgres

# PostgreSQL Logs
docker-compose logs postgres

# Neu starten
docker-compose restart postgres n8n
```

### Port bereits belegt

**Problem**: Port 8080 oder andere Ports sind bereits in Verwendung

**Lösung**:
Ändere die Ports in der `.env` Datei:
```env
KONG_PROXY_PORT=9080
N8N_PORT=9678
```

---

## 🏭 Produktion

### Sicherheits-Checkliste

Für Produktionsumgebungen:

- [ ] **Starke Passwörter**: Alle Default-Passwörter ändern
- [ ] **SSL/TLS**: HTTPS mit gültigen Zertifikaten konfigurieren
- [ ] **Firewall**: Nur notwendige Ports öffnen
- [ ] **API Keys**: Kong API Key Authentication aktivieren
- [ ] **Rate Limiting**: Angemessene Limits setzen
- [ ] **Backups**: Automatische Datenbank-Backups einrichten
- [ ] **Monitoring**: Log-Aggregation und Monitoring einrichten
- [ ] **Updates**: Regelmäßige Updates der Docker Images

### SSL/TLS mit Let's Encrypt

Für HTTPS-Unterstützung empfehlen wir einen Reverse Proxy wie:
- **Nginx Proxy Manager**
- **Traefik**
- **Caddy**

Beispiel mit Caddy vor Kong:

```caddyfile
api.example.com {
    reverse_proxy localhost:8080
}

n8n.example.com {
    reverse_proxy localhost:5678
}
```

### Backup-Strategie

#### PostgreSQL Backup

```bash
# Backup erstellen
docker-compose exec postgres pg_dump -U n8n n8n > backup_n8n_$(date +%Y%m%d).sql

# Backup wiederherstellen
docker-compose exec -T postgres psql -U n8n n8n < backup_n8n_20240101.sql
```

#### Volumes Backup

```bash
# n8n Daten
docker run --rm \
  -v docker_n8n_data:/data \
  -v $(pwd)/backups:/backup \
  alpine tar czf /backup/n8n_data_backup.tar.gz /data
```

### Ressourcen-Limits

Füge Resource Limits in `docker-compose.yml` hinzu:

```yaml
services:
  docling-api:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          memory: 2G
```

### Monitoring

Empfohlene Monitoring-Tools:
- **Prometheus** + **Grafana** für Metriken
- **ELK Stack** oder **Loki** für Logs
- **Kong Prometheus Plugin** für API-Metriken

---

## 📊 Performance-Tipps

### Docling API Optimierung

- Erhöhe Worker-Prozesse in der Produktion
- Verwende SSD-Storage für schnelleren Dateizugriff
- Konfiguriere passende Timeouts basierend auf Dokumentgröße

### n8n Performance

- Verwende Queue Mode für viele parallele Workflows
- Aktiviere PostgreSQL Connection Pooling
- Separate Workflow-Execution Nodes

### Kong Optimierung

- Aktiviere Caching für statische Antworten
- Nutze Kong's Load Balancing für mehrere Docling-Instanzen
- Konfiguriere Connection Pooling

---

## 🤝 Support & Beitragen

### Logs sammeln

Bei Problemen, sammle Logs:

```bash
docker-compose logs > logs.txt
```

### Nützliche Befehle

```bash
# Alle Container neu starten
docker-compose restart

# Spezifischen Container neu bauen
docker-compose build docling-api
docker-compose up -d docling-api

# Volumes löschen (VORSICHT: Löscht alle Daten!)
docker-compose down -v

# System aufräumen
docker system prune -a
```

---

## 📝 Lizenz

Siehe [LICENSE](LICENSE) Datei.

---

## 🔗 Ressourcen

- [Docling Dokumentation](https://github.com/DS4SD/docling)
- [n8n Dokumentation](https://docs.n8n.io)
- [Kong Gateway Dokumentation](https://docs.konghq.com)
- [FastAPI Dokumentation](https://fastapi.tiangolo.com)

---

**Viel Erfolg mit deinem Self-Hosted Docling Stack! 🚀**
