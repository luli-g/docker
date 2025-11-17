# 🚀 Schnellstart-Anleitung

## In 5 Minuten zum laufenden System

### 1️⃣ Voraussetzungen prüfen

```bash
# Docker Version prüfen
docker --version
docker-compose --version
```

Falls Docker fehlt:
```bash
chmod +x install-docker.sh
./install-docker.sh
# System neu starten
```

### 2️⃣ Konfiguration erstellen

```bash
# .env Datei erstellen
cp .env.example .env

# WICHTIG: Passwörter ändern!
nano .env
```

**Mindestens diese Zeilen ändern:**
```env
POSTGRES_PASSWORD=dein_sicheres_passwort_hier
N8N_PASSWORD=dein_n8n_passwort_hier
KONG_DB_PASSWORD=dein_kong_passwort_hier
```

### 3️⃣ System starten

```bash
# Alle Services starten
docker-compose up -d

# Warte ca. 2 Minuten, dann Kong konfigurieren
./kong-config.sh
```

### 4️⃣ Testen

#### Test 1: Health Check
```bash
curl http://localhost:8080/docling/health
```

Erwartete Ausgabe:
```json
{
  "status": "healthy",
  "docling_available": true,
  "version": "1.0.0"
}
```

#### Test 2: PDF konvertieren
```bash
# Erstelle Test-Datei
echo "# Test Dokument" > test.md

# Konvertiere
curl -X POST http://localhost:8080/docling/api/v1/convert \
  -F "file=@test.md" \
  -H "Accept: application/json"
```

### 5️⃣ UIs öffnen

- **n8n**: http://localhost:5678
  - Login: `admin` / Passwort aus `.env`

- **Konga (Kong Admin)**: http://localhost:1337
  - Neuen Account erstellen
  - Kong URL: `http://kong:8001`

- **API Dokumentation**: http://localhost:8000/docs

---

## ⚡ Wichtigste Befehle

```bash
# Status prüfen
docker-compose ps

# Logs anzeigen
docker-compose logs -f

# Services neu starten
docker-compose restart

# System stoppen
docker-compose down

# Alles inkl. Daten löschen
docker-compose down -v
```

---

## 🎯 Nächste Schritte

1. **n8n Workflow importieren**: `n8n-workflows/docling-pdf-converter.json`
2. **API erkunden**: http://localhost:8000/docs
3. **Kong konfigurieren**: http://localhost:1337
4. **Vollständige Anleitung lesen**: [README.md](README.md)

---

## ❓ Probleme?

```bash
# Alle Logs anzeigen
docker-compose logs

# Einzelnen Service debuggen
docker-compose logs -f docling-api

# Kong neu konfigurieren
./kong-config.sh

# Alles neu starten
docker-compose down
docker-compose up -d
```

Detailliertes Troubleshooting: siehe [README.md](README.md#troubleshooting)

---

**Viel Erfolg! 🎉**
