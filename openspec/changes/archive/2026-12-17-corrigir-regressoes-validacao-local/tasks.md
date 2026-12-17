## 1. Validação local

- [x] 1.1 Excluir os dois contratos do pacote isolado, registrar as exclusões no manifesto e validar composição e rejeições.
- [x] 1.2 Validar no teste os seis alvos, o snapshot de avaliação e a preservação da avaliação na criação.
- [x] 1.3 Corrigir recuperação de séries e validar substituição, falha, retry e mesclagem.
- [x] 1.4 Executar suíte completa, OpenSpec e pip check.

Evidência 1.1 — unittest tests.test_prepare_homologation: 7 aprovados.

Evidência 1.2 — unittest tests.test_admin_report_contracts: 4 aprovados (contrato local estático).

Evidência 1.3 — unittest tests.test_discovery: 16 aprovados, incluindo o novo caso de falha, retry e mesclagem.

Evidência 1.4 — .venv: python -B -m unittest discover -s tests -q: 816 aprovados, zero falhas e erros (baseline: 815, duas falhas e um erro). openspec validate --all: 41/41. Validação individual da change aprovada. python -B -m pip check: sem inconsistências. Validação local, sem aceite remoto ou de navegador.
