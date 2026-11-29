from typing import Dict, List


def criar_lotes(itens: List[str], tamanho_lote: int = 2) -> List[Dict]:
    if tamanho_lote < 1:
        raise ValueError("tamanho_lote deve ser maior ou igual a 1")

    lotes = []
    for indice in range(0, len(itens), tamanho_lote):
        fatia = itens[indice : indice + tamanho_lote]
        lotes.append({
            "lote_id": len(lotes) + 1,
            "itens": fatia,
        })
    return lotes