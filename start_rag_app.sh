#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="${GULDIA_ENV_ROOT:-$HOME/zahoor-microscopy-ai}"

if ss -ltn | grep -E ':7863\b' >/dev/null; then
    echo "HATA: 7863 portu kullanimda. Mevcut uygulamayi once durdurun."
    exit 1
fi

for url in http://127.0.0.1:7867/health http://127.0.0.1:7866/ http://127.0.0.1:7865/health; do
    if ! curl --noproxy '*' -fsS --max-time 5 "$url" >/dev/null; then
        echo "HATA: Model servisi hazir degil: $url"
        exit 1
    fi
done

LOG="logs/rag_app_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$LOG"
echo "GULDIA LIVE baslatiliyor. Modeller yeniden yuklenmeyecek."
echo "LOG: $LOG"
export GULDIA_RAG_SHADOW=1
exec "$ROOT/.venv/bin/python" -m uvicorn guldia_biology:app \
    --host 127.0.0.1 --port 7863 > >(tee -a "$LOG/server.log") 2>&1
