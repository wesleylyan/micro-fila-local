from pathlib import Path
from runner.executor import executar_worker
from runner.fila import FilaSQLite
from runner.inspecao import inspecionar_alvo
from runner.lotes import criar_lotes
from runner.progresso import exibir_resumo, log_etapa


def preparar_arquivos_teste(pasta: Path) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    textos = {
        "nota_01.txt": "Primeira nota de teste.\nLinha dois com palavras leves.",
        "nota_02.txt": "Segunda nota para testar lotes pequenos no terminal.",
        "nota_03.txt": "Terceira nota.\nProcessamento isolado sem GPU.\nFim.",
        "nota_04.txt": "Quarta nota de exemplo para verificar fila e retomada.",
    }
    for nome, texto in textos.items():
        destino = pasta / nome
        if not destino.exists():
            destino.write_text(texto, encoding="utf-8")


def main() -> None:
    pasta_entrada = Path("teste_arquivos")
    pasta_saida = Path("saida")
    preparar_arquivos_teste(pasta_entrada)

    log_etapa("inspeção", f"Verificando '{pasta_entrada}'...")
    info = inspecionar_alvo(str(pasta_entrada), extensoes=[".txt"])
    if not info["valido"]:
        log_etapa("erro", info["motivo"])
        return

    log_etapa("inspeção", f"{info['total_arquivos']} arquivo(s) encontrado(s).")
    lotes = criar_lotes(info["arquivos"], tamanho_lote=2)
    log_etapa("lotes", f"{len(lotes)} lote(s) criado(s) (tamanho 2).")

    fila = FilaSQLite("fila_teste.db")
    novos = fila.enfileirar_lotes(lotes)
    log_etapa("fila", f"{novos} novo(s) item(ns) adicionado(s) à fila.")

    while True:
        item = fila.proximo_pendente()
        if not item:
            break

        resumo_atual = fila.resumo()
        andamento = f"{resumo_atual['done']}/{resumo_atual['total']}"
        log_etapa(
            "execução",
            f"[{andamento} concluídos] Lote {item['lote_id']} -> {Path(item['alvo']).name}",
        )
        fila.marcar_executando(item["id"])

        resultado = executar_worker(
            "workers/exemplo_texto.py",
            [item["alvo"], str(pasta_saida)],
            timeout=15,
        )

        if resultado["ok"]:
            fila.marcar_concluido(item["id"])
            log_etapa("ok", resultado["stdout"] or "Concluído")
        else:
            fila.marcar_falha(item["id"], resultado["erro"])
            log_etapa("falha", f"{Path(item['alvo']).name}: {resultado['erro']}")

    log_etapa("conclusão", "Processamento encerrado.")
    exibir_resumo(fila.resumo())


if __name__ == "__main__":
    main()