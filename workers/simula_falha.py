import sys
import time
from pathlib import Path


def main() -> int:
    if len(sys.argv) < 2:
        print("Uso: simula_falha.py <arquivo> [--erro] [--dormir N]", file=sys.stderr)
        return 1

    alvo = Path(sys.argv[1])
    args = sys.argv[2:]

    if "--dormir" in args:
        idx = args.index("--dormir")
        segundos = float(args[idx + 1])
        time.sleep(segundos)

    if "--erro" in args or "erro" in alvo.stem.lower():
        print(f"Falha simulada ao processar: {alvo.name}", file=sys.stderr)
        return 2

    print(f"Simulação OK: {alvo.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())