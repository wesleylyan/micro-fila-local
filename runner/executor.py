import subprocess
import sys
from typing import Dict


def executar_worker(script_worker: str, args_extras: list[str], timeout: int = 30) -> Dict:
    comando = [sys.executable, script_worker, *args_extras]
    try:
        proc = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if proc.returncode == 0:
            return {"ok": True, "stdout": proc.stdout.strip(), "erro": ""}
        return {
            "ok": False,
            "stdout": proc.stdout.strip(),
            "erro": proc.stderr.strip() or f"Código de saída {proc.returncode}",
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "stdout": "", "erro": f"Timeout após {timeout}s"}
    except Exception as exc:
        return {"ok": False, "stdout": "", "erro": str(exc)}