#!/bin/bash
# Kong API Gateway Konfigurationsskript
# Konfiguriert Services und Routes für Docling und n8n

set -e

echo "⏳ Warte auf Kong Gateway..."
sleep 10

KONG_ADMIN_URL="http://localhost:8001"

# Funktion zum Prüfen ob Kong bereit ist
wait_for_kong() {
    echo "🔍 Prüfe Kong Status..."
    MAX_RETRIES=30
    RETRY_COUNT=0

    while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
        if curl -s "${KONG_ADMIN_URL}/status" > /dev/null 2>&1; then
            echo "✅ Kong ist bereit!"
            return 0
        fi
        echo "⏳ Warte auf Kong... ($((RETRY_COUNT+1))/$MAX_RETRIES)"
        sleep 2
        RETRY_COUNT=$((RETRY_COUNT+1))
    done

    echo "❌ Kong ist nicht erreichbar nach $MAX_RETRIES Versuchen"
    exit 1
}

# Funktion zum Erstellen eines Service
create_service() {
    local service_name=$1
    local service_url=$2

    echo "📝 Erstelle Service: $service_name"

    # Prüfe ob Service bereits existiert
    if curl -s "${KONG_ADMIN_URL}/services/${service_name}" > /dev/null 2>&1; then
        echo "ℹ️  Service $service_name existiert bereits, wird aktualisiert..."
        curl -s -X PATCH "${KONG_ADMIN_URL}/services/${service_name}" \
            -d "url=${service_url}" > /dev/null
    else
        curl -s -X POST "${KONG_ADMIN_URL}/services" \
            -d "name=${service_name}" \
            -d "url=${service_url}" > /dev/null
    fi

    echo "✅ Service $service_name konfiguriert"
}

# Funktion zum Erstellen einer Route
create_route() {
    local service_name=$1
    local route_path=$2
    local route_name=$3

    echo "📝 Erstelle Route: $route_name für $service_name"

    # Prüfe ob Route bereits existiert
    if curl -s "${KONG_ADMIN_URL}/routes/${route_name}" > /dev/null 2>&1; then
        echo "ℹ️  Route $route_name existiert bereits, überspringen..."
    else
        curl -s -X POST "${KONG_ADMIN_URL}/services/${service_name}/routes" \
            -d "name=${route_name}" \
            -d "paths[]=${route_path}" \
            -d "strip_path=false" > /dev/null
    fi

    echo "✅ Route $route_name konfiguriert"
}

# Funktion zum Hinzufügen von Plugins
add_plugin() {
    local service_name=$1
    local plugin_name=$2
    shift 2
    local plugin_config="$@"

    echo "🔌 Füge Plugin hinzu: $plugin_name für $service_name"

    curl -s -X POST "${KONG_ADMIN_URL}/services/${service_name}/plugins" \
        -d "name=${plugin_name}" \
        ${plugin_config} > /dev/null

    echo "✅ Plugin $plugin_name hinzugefügt"
}

# Hauptkonfiguration
wait_for_kong

echo ""
echo "🚀 Starte Kong Konfiguration..."
echo ""

# ===========================================
# Docling API Service
# ===========================================
echo "📦 Konfiguriere Docling API..."
create_service "docling-api" "http://docling-api:8000"
create_route "docling-api" "/docling" "docling-route"

# Rate Limiting für Docling API (100 Anfragen pro Minute)
add_plugin "docling-api" "rate-limiting" \
    -d "config.minute=100" \
    -d "config.policy=local"

# CORS Plugin für Docling API
add_plugin "docling-api" "cors" \
    -d "config.origins=*" \
    -d "config.methods=GET" \
    -d "config.methods=POST" \
    -d "config.methods=DELETE" \
    -d "config.headers=Accept" \
    -d "config.headers=Content-Type" \
    -d "config.credentials=true" \
    -d "config.max_age=3600"

echo ""

# ===========================================
# n8n Service
# ===========================================
echo "📦 Konfiguriere n8n Workflow Service..."
create_service "n8n-service" "http://n8n:5678"
create_route "n8n-service" "/n8n" "n8n-route"

# Rate Limiting für n8n (300 Anfragen pro Minute)
add_plugin "n8n-service" "rate-limiting" \
    -d "config.minute=300" \
    -d "config.policy=local"

echo ""

# ===========================================
# Request Transformer für bessere Logs
# ===========================================
echo "📝 Konfiguriere Logging..."

# Request Size Limiting (50MB für Docling)
add_plugin "docling-api" "request-size-limiting" \
    -d "config.allowed_payload_size=50"

echo ""
echo "✅ Kong Konfiguration abgeschlossen!"
echo ""
echo "📊 Übersicht der konfigurierten Services:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔹 Docling API:  http://localhost:8080/docling"
echo "🔹 n8n Workflow: http://localhost:8080/n8n"
echo "🔹 Kong Admin:   http://localhost:8001"
echo "🔹 Kong GUI:     http://localhost:8002"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "💡 Teste die Services mit:"
echo "   curl http://localhost:8080/docling/health"
echo ""
