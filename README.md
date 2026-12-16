# Pharma Anomaly Monitor

Sistema de monitoramento de processo com detecção de anomalias para manufatura farmacêutica (projeto de portfólio).

Evolução do projeto de estudo [`monitor-processo`](https://github.com/marcostullio99/monitor-processo), unindo automação industrial e Python.

## Exemplo com dados simulados

![Gráfico de controle de 24 horas de temperatura, com quatro leituras marcadas fora dos limites](docs/images/temperatura-simulada.png)

O monitor analisou 288 leituras simuladas de temperatura. As linhas pontilhadas indicam os limites de controle e os quatro pontos vermelhos marcam as leituras fora desses limites.

Para reproduzir o gráfico, instale as dependências conforme [Como rodar](#como-rodar) e execute estes comandos a partir da raiz do repositório. Use uma pasta nova para que o monitor gere o CSV simulado nessa pasta.

```bash
mkdir demo-simulada
cd demo-simulada
python ../monitor.py
```

A execução gera `dados_biorreator.csv`, `grafico_monitor.png` (temperatura) e `grafico_ph.png` (pH) dentro da pasta `demo-simulada`.

## Como funciona (v0.3)

- Lê temperatura e pH de um CSV via uma função genérica de leitura (`ler_coluna`), ou gera dados simulados de 24h (uma leitura a cada 5 min) para as duas variáveis
- Calcula os limites de controle estatístico (média ± 3 desvios padrão), ignorando os próprios outliers no cálculo da média/desvio
- Marca como anomalia tudo que sai dos limites
- Gera um relatório no terminal e um gráfico de controle para cada variável (`grafico_monitor.png` para a temperatura, `grafico_ph.png` para o pH), a partir de uma função `plotar()` genérica (título, unidade e arquivo configuráveis)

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
