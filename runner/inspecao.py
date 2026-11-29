from pathlib import Path
from typing import Dict, List


def inspecionar_alvo(caminho: str, extensoes: List[str] | None = None) -> Dict:
    alvo = Path(caminho)
    ext_permitidas = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in (extensoes or [".txt"])}

    if not alvo.exists():
        return {
            "valido": False,
            "motivo": f"Caminho não encontrado: {alvo}",
            "arquivos": [],
        }

    if alvo.is_file():
        arquivos = [alvo] if alvo.suffix.lower() in ext_permitidas else []
    else:
        arquivos = sorted(
            p for p in alvo.rglob("*")
            if p.is_file() and p.suffix.lower() in ext_permitidas
        )

    return {
        "valido": len(arquivos) > 0,
        "motivo": "OK" if arquivos else "Nenhum arquivo compatível encontrado.",
        "origem": str(alvo.resolve()),
        "total_arquivos": len(arquivos),
        "arquivos": [str(p.resolve()) for p in arquivos],
    }