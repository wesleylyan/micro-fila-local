from pathlib import Path
from runner.executor import executar_worker
from runner.fila import FilaSQLite
from runner.lotes import criar_lotes
from runner.progresso import exibir_resumo, log_etapa


def rodar_ciclo(fila: FilaSQLite, script_worker: str, args_fn, timeout: int) -> None:
    while True:
        item = fila.proximo_pendente()
        if not item:
            break

        nome = Path(item["alvo"]).name
        log_etapa("execução", f"Item {item['id']} -> {nome} (tentativa {item['tentativas'] + 1})")
        fila.marcar_executando(item["id"])

        res = executar_worker(script_worker, args_fn(item["alvo"]), timeout=timeout)
        if res["ok"]:
            fila.marcar_concluido(item["id"])
            log_etapa("ok", f"{nome} concluído")
        else:
            fila.marcar_falha(item["id"], res["erro"])
            log_etapa("falha", f"{nome} -> {res['erro']}")


def main() -> None:
    db_sim = "fila_simulacao.db"
    Path(db_sim).unlink(missing_ok=True)

    alvos = [
        "ok_01.txt",
        "erro_02.txt",
        "lento_03.txt",
        "ok_04.txt",
    ]
    lotes = criar_lotes(alvos, tamanho_lote=2)
    fila = FilaSQLite(db_sim)
    fila.enfileirar_lotes(lotes)

    log_etapa("simulação 1", "Executando com erro forçado e timeout=2s...")
    rodar_ciclo(
        fila=fila,
        script_worker="workers/simula_falha.py",
        args_fn=lambda a: [a, "--dormir", "4"] if "lento" in a else [a],
        timeout=2,
    )
    exibir_resumo(fila.resumo())

    reabertos = fila.reabrir_falhas()
    log_etapa("simulação 2", f"Reabrindo {reabertos} item(ns) com falha sem dormir...")
    rodar_ciclo(
        fila=fila,
        script_worker="workers/simula_falha.py",
        args_fn=lambda a: [a],
        timeout=5,
    )
    exibir_resumo(fila.resumo())


if __name__ == "__main__":
    main()