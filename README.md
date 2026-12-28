# Pharma Anomaly Monitor

Projeto de portfólio em Python que lê medições de temperatura e pH de um biorreator em CSV. O programa gera gráficos com os limites de controle e marca as leituras fora da faixa.

Evolução do projeto de estudo [`monitor-processo`](https://github.com/marcostullio99/monitor-processo), unindo automação industrial e Python.

## Exemplo com dados simulados

![Gráfico de controle de 24 horas de temperatura, com quatro leituras marcadas fora dos limites](docs/images/temperatura-simulada.png)

Quatro das 288 leituras simuladas, feitas a cada cinco minutos, ficaram fora dos limites de controle. Às 12h30, por exemplo, a temperatura de 34,60 °C ficou abaixo do limite inferior de 36,24 °C.

Execute os comandos na raiz do repositório. Use uma pasta nova para que o monitor gere o CSV simulado.

```bash
python -m pip install -r requirements.txt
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

## CSV de entrada

Para usar seus próprios dados, salve `dados_biorreator.csv` na pasta em que você executa o comando. Use UTF-8 sem BOM, vírgula entre as colunas e ponto como separador decimal.

O cabeçalho deve conter `timestamp`, `temperatura` (em °C) e `ph`. Use `AAAA-MM-DD HH:MM` para a data e a hora e inclua pelo menos duas leituras válidas de cada variável.

```csv
timestamp,temperatura,ph
2026-01-01 08:00,20.1,6.9
2026-01-01 08:05,20.3,7.0
2026-01-01 08:10,20.2,7.1
```

Se o arquivo não existir, o programa cria um CSV com dados simulados nessa pasta.

## Testes

```bash
pip install -r requirements.txt
pytest -v
```

Os testes cobrem o cálculo dos limites de controle, a detecção de anomalias e a leitura genérica de colunas (`ler_coluna`). O GitHub Actions executa a suíte em pushes para `main` e pull requests com destino a `main`.

## Próximos passos

- Ler dados de mais variáveis (pressão, oxigênio dissolvido)
- Alertas em tempo real
- API com Django para consultar o histórico
- Dashboard web
