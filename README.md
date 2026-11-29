# micro-fila-local

Executa processos longos em micro-etapas com **inspeção prévia**, **fila persistente em disco**, **acompanhamento de progresso no terminal** e **workers isolados por subprocesso**.

Pensado para quem trabalha via terminal sem GPU ou com pouca RAM e quer evitar dependências frágeis no núcleo do projeto.

## Fluxo do pipeline

1. **Inspeção (`runner/inspecao.py`)**: valida o objetivo, mapeia arquivos/alvos, checa pré-requisitos e gera o plano antes de rodar.
2. **Fatiamento (`runner/lotes.py`)**: divide os alvos em unidades pequenas ou lotes curtos.
3. **Fila (`runner/fila.py`)**: persiste estados (`pending`, `running`, `done`, `failed`) e permite retomar de onde parou.
4. **Progresso (`runner/progresso.py`)**: exibe etapa atual, item ativo, contagem e resumo final no terminal.
5. **Execução (`runner/executor.py`)**: dispara *workers* isolados via `subprocess` com controle de tempo e saída.

## Estrutura inicial

- `runner/`: núcleo de inspeção, lotes, fila, progresso e execução.
- `workers/`: *workers* leves e adaptadores de subprocesso/CLI.
- `exemplos/`: fluxos de demonstração.

## Status

Estrutura inicial em construção (esqueletos e módulos base sendo implementados passo a passo).

## Como testar

Na raiz do repositório, execute o pipeline básico do teste de arquivos:

```bash
python -m exemplos.pipeline_basico