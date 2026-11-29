from datetime import datetime
from typing import Dict


def log_etapa(etapa: str, mensagem: str) -> None:
    agora = datetime.now().strftime("%H:%M:%S")
    print(f"[{agora}] [{etapa.upper()}] {mensagem}")


def exibir_resumo(resumo: Dict[str, int]) -> None:
    print("\n--- RESUMO DA FILA ---")
    print(f"Total:      {resumo.get('total', 0)}")
    print(f"Concluídos: {resumo.get('done', 0)}")
    print(f"Falhas:     {resumo.get('failed', 0)}")
    print(f"Pendentes:  {resumo.get('pending', 0)}")
    print("----------------------\n")