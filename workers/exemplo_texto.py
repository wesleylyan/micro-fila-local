import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) < 3:
        print("Uso: exemplo_texto.py <arquivo_entrada> <pasta_saida>", file=sys.stderr)
        return 1

    origem = Path(sys.argv[1])
    pasta_saida = Path(sys.argv[2])
    pasta_saida.mkdir(parents=True, exist_ok=True)

    if not origem.exists():
        print(f"Arquivo não encontrado: {origem}", file=sys.stderr)
        return 1

    conteudo = origem.read_text(encoding="utf-8", errors="replace")
    linhas = conteudo.splitlines()
    palavras = conteudo.split()

    destino = pasta_saida / f"{origem.stem}_resumo.txt"
    destino.write_text(
        f"arquivo: {origem.name}\nlinhas: {len(linhas)}\npalavras: {len(palavras)}\n",
        encoding="utf-8",
    )
    print(f"Gerado: {destino.name} ({len(palavras)} palavras)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())