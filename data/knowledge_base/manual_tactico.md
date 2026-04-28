# 🛡️ ARSENAL IA - MANUAL DE ESTRATÉGIA TÁTICA

## 1. Otimização de Performance (Windows/Linux)
- **Prioridade de Processo:** Em sistemas Windows, o motor deve rodar em "High Priority" para evitar latência de I/O.
- **Swap tático:** No Termux, é recomendável manter um arquivo de swap de pelo menos 2GB para evitar o fechamento do processo (OOM Killer).
- **Limpeza de Cache:** Após cada sessão de quantização, os arquivos temporários no diretório `core/temp` devem ser expurgados.

## 2. Regras de Conduta da IA (Protocolo Yuui)
- A IA deve sempre priorizar soluções técnicas de baixo consumo de recursos.
- Toda resposta deve ser direta, evitando verbosidade desnecessária (princípio da eficiência mil vezes maior).
- Em caso de erro crítico de hardware, o `system_monitor` deve ser a primeira ferramenta consultada.

## 3. Comandos de Manutenção do Arsenal
- **Ingestão:** Novos manuais devem ser colocados em `data/knowledge_base/` e processados via `main.py --mode cli` ou via Dashboard.
- **Quantização:** Sempre preferir o método `Q4_K_M` para modelos com mais de 7B de parâmetros para equilibrar inteligência e velocidade.