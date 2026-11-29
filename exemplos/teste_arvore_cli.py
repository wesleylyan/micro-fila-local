from pathlib import Path
import sys
from runner.executor import executar_worker
from runner.fila import FilaSQLite
from runner.inspecao import inspecionar_alvo, verificar_destino_gravavel
from runner.lotes import criar_lotes
from runner.progresso import exibir_resumo, log_etapa


def preparar_arvore_teste(base: Path) -> None:
    arquivos = {
        base / "geral" / "intro.txt": "Arquivo na subpasta geral.\nSegunda linha.",
        base / "notas" / "diario" / "dia01.txt": "Registro em subpasta aninhada para testar espelho.",
        base / "notas" / "ideias.txt": "Lista curta de ideias sem GPU.",
    }
    for caminho, conteudo in arquivos.items():
        caminho.parent.mkdir(parents=True, exist_ok=True)
        if not caminho.exists():
            caminho.write_text(conteudo, encoding="utf-8")


def main() -> None:
    pasta_entrada = Path("raiz_teste")
    pasta_saida = Path("saida_arvore")
    db_path = "fila_arvore_cli.db"

    preparar_arvore_teste(pasta_entrada)

    log_etapa("inspeção", f"Inspecionando '{pasta_entrada}'...")
    info = inspecionar_alvo(str(pasta_entrada), extensoes=[".txt"])
    if not info["valido"]:
        log_etapa("erro", info["motivo"])
        return

    log_etapa(
        "inspeção",
        f"{info['total_arquivos']} arquivo(s) | {info['tamanho_total_bytes']} bytes | unidade: {info['unidade']}",
    )

    destino_info = verificar_destino_gravavel(str(pasta_saida))
    if not destino_info["gravavel"]:
        log_etapa("erro", f"Destino inválido: {destino_info['motivo']}")
        return

    lotes = criar_lotes(info["arquivos"], tamanho_lote=2)
    fila = FilaSQLite(db_path)
    novos = fila.enfileirar_lotes(lotes)
    log_etapa("fila", f"{novos} novo(s) item(ns) enfileirado(s) em {len(lotes)} lote(s).")

    # Mapeia cada caminho absoluto aos metadados da inspeção (relativo, subpasta etc.)
    mapa_itens = {item["alvo"]: item for item in info["itens"]}

    while True:
        item = fila.proximo_pendente()
        if not item:
            break

        alvo_str = item["alvo"]
        meta = mapa_itens.get(alvo_str, {})
        relativo = meta.get("relativo", Path(alvo_str).name)

        resumo_atual = fila.resumo()
        log_etapa(
            "execução",
            f"[{resumo_atual['done']}/{resumo_atual['total']}] Lote {item['lote_id']} -> {relativo}",
        )
        fila.marcar_executando(item["id"])

        args_subpro = [
            "--cmd", sys.executable,
            "--alvo", alvo_str,
            "--saida", str(pasta_saida),
            "--base", info["base"],
            "--timeout", "20",
            "--",
            "workers/espelha_txt.py",
            "--entrada", "{alvo}",
            "--saida", "{saida_espelhada}",
        ]

        res = executar_worker("workers/subpro_cli.py", args_subpro, timeout=25)
        if res["ok"]:
            fila.marcar_concluido(item["id"])
            log_etapa("ok", res["stdout"] or f"Concluído: {relativo}")
        else:
            fila.marcar_falha(item["id"], res["erro"])
            log_etapa("falha", f"{relativo} -> {res['erro']}")

    log_etapa("conclusão", "Teste de árvore via subpro_cli encerrado.")
    exibir_resumo(fila.resumo())


if __name__ == "__main__":
    main()