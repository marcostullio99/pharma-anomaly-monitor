# Contribuindo

Obrigado pelo interesse em contribuir com o pharma-anomaly-monitor!

Este é um projeto de portfólio pessoal, mas sugestões, correções e issues são bem-vindas.

## Como contribuir

1. Abra uma issue descrevendo o bug ou a melhoria antes de um PR grande, para alinhar o escopo.
2. Faça um fork do repositório e crie uma branch a partir da `main` com um nome descritivo (ex.: `fix-leitura-csv`, `feat-alertas-temperatura`).
3. Instale as dependências e rode os testes localmente antes de abrir o PR:

   ```bash
   pip install -r requirements.txt
   pytest -v
   ```

4. Garanta que o CI (GitHub Actions) passe no seu PR — ele roda os testes automaticamente a cada push.

## Padrões do projeto

- Siga o estilo já usado no código (funções pequenas e com nomes descritivos, como `ler_coluna` e `plotar`).
- Trate exceções específicas (ex.: `ValueError`, `FileNotFoundError`) em vez de um `except` genérico.
- Nunca commite segredos, credenciais ou caminhos de arquivo locais.
- Adicione ou ajuste testes em `test_monitor.py` sempre que mudar um comportamento.
- Mensagens de commit claras e específicas (em inglês, seguindo o padrão já usado no histórico do repositório).

## Dúvidas

Abra uma issue — toda sugestão de melhoria é bem-vinda.
