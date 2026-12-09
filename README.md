# Pharma Anomaly Monitor

Sistema de monitoramento de processo com detecção de anomalias para manufatura farmacêutica (projeto de portfólio).

Evolução do projeto de estudo [`monitor-processo`](https://github.com/marcostullio99/monitor-processo), unindo automação industrial e Python.

## Como funciona (v0.3)

- Lê temperatura e pH de um CSV via uma função genérica de leitura (`ler_coluna`), ou gera dados simulados de 24h (uma leitura a cada 5 min) para as duas variáveis
- Calcula os limites de controle estatístico (média ± 3 desvios padrão), ignorando os próprios outliers no cálculo da média/desvio
- Marca como anomalia tudo que sai dos limites
- Gera um relatório no terminal para as duas variáveis e um gráfico da temperatura (`grafico_monitor.png`) — o gráfico do pH é o próximo passo

## Como rodar

```bash
pip install -r requirements.txt
python monitor.py
```

## Testes

```bash
pip install -r requirements.txt
pytest -v
```

Os testes cobrem o cálculo dos limites de controle, a detecção de anomalias e a leitura genérica de colunas (`ler_coluna`). O repositório também roda esses testes automaticamente a cada push via GitHub Actions.

## Próximos passos

- Ler dados de mais variáveis (pressão, oxigênio dissolvido)
- Gráfico também para o pH (hoje só a temperatura é plotada)
- Alertas em tempo real
- API com Django para consultar o histórico
- Dashboard web

## O que usei

- Funções, listas e tuplas
- Tratamento de exceções (try/except) na leitura do arquivo
- Leitura e escrita de CSV
- Testes automatizados com pytest
- Integração contínua com GitHub Actions
- Versionamento com Git e GitHub
