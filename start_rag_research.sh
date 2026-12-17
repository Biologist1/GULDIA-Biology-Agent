#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

ROOT="${GULDIA_ENV_ROOT:-$HOME/zahoor-microscopy-ai}"
LOG="logs/rag_research_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$LOG"

PIDS=()

cleanup() {
    for pid in "${PIDS[@]}"; do
        kill "$pid" 2>/dev/null || true
    done
    echo "Guldia NLP servisleri kapatildi."
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

if ss -ltn | grep -E ':(7863|7865|7866|7867)\b' > /dev/null
then
    echo "HATA: Gerekli portlardan biri kullanimda."
    exit 1
fi

LIBS=$(find "$ROOT/.venv-vc/lib" \
-type d \( -path '*/nvidia/*/lib' \
-o -path '*/torch/lib' \) \
| paste -sd: -)

wait_ready() {
    local pid="$1"
    local url="$2"
    local limit="$3"

    for ((i=0; i<limit; i++)); do
        if ! kill -0 "$pid" 2>/dev/null; then
            return 1
        fi

        if curl -fsS --max-time 1 \
            "$url" >/dev/null 2>&1; then
            return 0
        fi

        sleep 1
    done
    return 1
}

echo "[1/4] Bilimsel RAG yukleniyor..."

.venv-rag/bin/python -u rag_service.py > "$LOG/rag.log" 2>&1 &
RAG_PID=$!
PIDS+=("$RAG_PID")

wait_ready "$RAG_PID" http://127.0.0.1:7867/health 120 || {
    echo "RAG hatasi: $LOG/rag.log"
    tail -n 25 "$LOG/rag.log"
    exit 1
}

echo "RAG: HAZIR"
echo "[2/4] Faster Whisper yukleniyor..."

LD_LIBRARY_PATH="$LIBS:${LD_LIBRARY_PATH:-}" \
"$ROOT/.venv/bin/python" -u asr_audit_service.py \
> "$LOG/asr.log" 2>&1 &

ASR_PID=$!
PIDS+=("$ASR_PID")

wait_ready "$ASR_PID" \
http://127.0.0.1:7866/ 90 || {
    echo "ASR hatasi: $LOG/asr.log"
    exit 1
}

echo "ASR: HAZIR"

echo "[3/4] ChatterboxVC yukleniyor..."

env -u LD_LIBRARY_PATH \
"$ROOT/.venv-tts/bin/python" -u voice_v1_service.py \
> "$LOG/voice.log" 2>&1 &

VC_PID=$!
PIDS+=("$VC_PID")

wait_ready "$VC_PID" \
http://127.0.0.1:7865/health 180 || {
    echo "VC hatasi: $LOG/voice.log"
    exit 1
}

echo "VOICE CONVERSION: HAZIR"

echo "[4/4] Guldia NLP baslatiliyor..."

GULDIA_RAG_SHADOW=1 "$ROOT/.venv/bin/python" -m uvicorn \
guldia_biology:app \
--host 127.0.0.1 --port 7863 \
> >(tee -a "$LOG/server.log") 2>&1 &

APP_PID=$!
PIDS+=("$APP_PID")

wait_ready "$APP_PID" \
http://127.0.0.1:7863/ 60 || {
    echo "Sunucu hatasi: $LOG/server.log"
    exit 1
}

echo ""
echo "=============================="
echo " GULDIA RAG RESEARCH - HAZIR"
echo " http://localhost:7863"
echo " LOG: $LOG"
echo "=============================="

wait -n "${PIDS[@]}"

