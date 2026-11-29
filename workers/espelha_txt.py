import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Processa um arquivo de texto e salva em destino espelhado.")
    parser.add_argument("--entrada", required=True)
    parser.add_argument("--saida", required=True)
    args = parser.parse_args()

    origem = Path(args.entrada)
    destino = Path(args.saida)
    destino.parent.mkdir(parents=True, exist_ok=True)

    texto = origem.read_text(encoding="utf-8", errors="replace")
    linhas = len(texto.splitlines())
    palavras = len(texto.split())

    destino.write_text(
        f"origem: {origem.name}\nlinhas: {linhas}\npalavras: {palavras}\n",
        encoding="utf-8",
    )
    print(f"Salvo em: {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())