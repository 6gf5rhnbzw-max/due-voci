# Salva la copia di riserva degli studi per tutte le patologie (da Rieti, 150 km).
# Uso: uv run python scarica_studi.py
import json
from datetime import datetime

from studi import BASE, COPIA, scarica

opzioni = json.loads((BASE / "data" / "opzioni.json").read_text(encoding="utf-8"))
per_query = {}
for p in opzioni["patologie"]:
    per_query[p["query"]] = scarica(p["query"])
    print(f"{p['it']}: {len(per_query[p['query']])} studi")

COPIA.write_text(
    json.dumps({"scaricato": datetime.now().strftime("%d/%m/%Y %H:%M"), "per_query": per_query}, ensure_ascii=False),
    encoding="utf-8",
)
print(f"Salvato in {COPIA}")
