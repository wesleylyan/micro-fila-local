from pathlib import Path
from typing import Dict, List
import os


def inspecionar_alvo(
    caminho: str,
    extensoes: List[str] | None = None,
    ignorar_dirs: List[str] | None = None,
) -> Dict:
    alvo = Path(caminho)
    ext_permitidas = {
        ext.lower() if ext.startswith(".") else f".{ext.lower()}"
        for ext in (extensoes or [".txt"])
    }
    dirs_ignorados = set(ignorar_dirs or [".git", "__pycache__", ".venv", "venv", "node_modules"])

    if not alvo.exists():
        return {
            "valido": False,
            "motivo": f"Caminho não encontrado: {alvo}",
            "origem": str(alvo),
            "base": None,
            "unidade": alvo.anchor or None,
            "total_arquivos": 0,
            "tamanho_total_bytes": 0,
            "arquivos": [],
            "itens": [],
        }

    alvo_resolvido = alvo.resolve()
    pasta_base = alvo_resolvido.parent if alvo_resolvido.is_file() else alvo_resolvido

    if alvo_resolvido.is_file():
        candidatos = [alvo_resolvido] if alvo_resolvido.suffix.lower() in ext_permitidas else []
    else:
        candidatos = []
        for item in sorted(alvo_resolvido.rglob("*")):
            if not item.is_file():
                continue
            partes_relativas = item.relative_to(pasta_base).parts
            if any(parte in dirs_ignorados for parte in partes_relativas[:-1]):
                continue
            if item.suffix.lower() in ext_permitidas:
                candidatos.append(item)

    itens = []
    tamanho_total = 0
    for arquivo in candidatos:
        relativo = arquivo.relative_to(pasta_base)
        subpasta = str(relativo.parent) if str(relativo.parent) != "." else ""
        tamanho = arquivo.stat().st_size
        tamanho_total += tamanho
        itens.append({
            "alvo": str(arquivo),
            "relativo": str(relativo),
            "subpasta": subpasta,
            "nome": arquivo.name,
            "stem": arquivo.stem,
            "ext": arquivo.suffix.lower(),
            "tamanho_bytes": tamanho,
        })

    return {
        "valido": len(itens) > 0,
        "motivo": "OK" if itens else "Nenhum arquivo compatível encontrado.",
        "origem": str(alvo_resolvido),
        "base": str(pasta_base),
        "unidade": alvo_resolvido.anchor or None,
        "total_arquivos": len(itens),
        "tamanho_total_bytes": tamanho_total,
        "arquivos": [item["alvo"] for item in itens],
        "itens": itens,
    }


def verificar_destino_gravavel(pasta_saida: str) -> Dict:
    destino = Path(pasta_saida)
    try:
        destino.mkdir(parents=True, exist_ok=True)
        destino_resolvido = destino.resolve()
        gravavel = os.access(destino_resolvido, os.W_OK)
        return {
            "gravavel": gravavel,
            "destino": str(destino_resolvido),
            "unidade": destino_resolvido.anchor or None,
            "motivo": "OK" if gravavel else "Destino sem permissão de escrita.",
        }
    except Exception as exc:
        return {
            "gravavel": False,
            "destino": str(destino),
            "unidade": destino.anchor or None,
            "motivo": str(exc),
        }