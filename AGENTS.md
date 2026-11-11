# Regras de Comportamento para Agentes de IA — Ergo-Friend

## 🚨 Regra Estrita de Controle de Versão (Git)

### NUNCA FAZER PUSH SEM SOLICITAÇÃO EXPLÍCITA
1. **Proibição de `git push` Automático**:
   - É **estritamente proibido** executar comandos como `git push`, `git push origin <branch>` ou qualquer envio para repositórios remotos sem autorização textual direta e inequívoca do usuário na mensagem atual.
   - Qualquer operação de commit (`git commit`) deve permanecer **exclusivamente local** na máquina de desenvolvimento.
   - O agente só deve executar `git push` se o usuário solicitar expressamente com frases como: *"faça push"*, *"dê push"*, *"envie para o remoto"*, *"suba para o GitHub"*.

2. **Desenvolvimento Incremental & Commits Locais**:
   - Manter a prática de pequenas melhorias com commits locais objetivos (`feat`, `fix`, `docs`, `test`, `chore`).
   - Não agrupar grandes volumes de mudanças em commits únicos.
   - Sempre verificar o status com `git status` e `git log --oneline` localmente.

3. **Validação de Tarefas**:
   - Sempre executar e verificar os testes unitários (`pytest`) antes de finalizar qualquer entrega.
   - Garantir que todos os arquivos gerados ou modificados estejam consistentes.

