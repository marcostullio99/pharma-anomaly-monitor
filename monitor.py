"""
Monitor de Processo com Deteccao de Anomalias - v0.3 (pharma-anomaly-monitor)
Evolucao do projeto de estudo monitor-processo: detecta anomalias na temperatura
e no pH de um biorreator (processo farmaceutico).

Etapas:
1. Gera dados simulados (ou le um CSV real, se existir)
2. Le cada variavel de processo com uma funcao generica de leitura (ler_coluna)
3. Calcula media, desvio padrao e limites de controle (media +/- 3 sigma)
4. Marca os pontos fora dos limites como anomalias
5. Gera um grafico para cada variavel (temperatura e pH) e um relatorio no terminal
"""

import csv
import random
import statistics
import sys
from datetime import datetime, timedelta

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

ARQUIVO_DADOS = "dados_biorreator.csv"
SETPOINT = 37.0  # graus C - temperatura ideal do processo
SETPOINT_PH = 7.0  # pH ideal do processo
N_LEITURAS = 288  # 24h com uma leitura a cada 5 min
MIN_LEITURAS = 2

# Faixa fisicamente possivel de cada variavel. Usada para rejeitar dado
# corrompido que ainda assim e um numero valido (ex.: um sensor relatando
# -500 graus por falha eletrica, ou um pH de 20, impossivel na escala 0-14).
LIMITES_FISICOS = {
    "temperatura": (-273.15, 1000.0),
    "ph": (0.0, 14.0),
}


def gerar_dados_simulados(caminho, n=N_LEITURAS):
    """Cria um CSV com leituras de temperatura e pH, e algumas anomalias propositais."""
    random.seed(7)
    inicio = datetime(2026, 12, 1, 0, 0)
    anomalias_temp = {60: 39.2, 61: 39.5, 150: 34.6, 230: 39.8}  # indice: valor
    anomalias_ph = {100: 7.9, 101: 8.0, 200: 6.1}  # indice: valor

    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["timestamp", "temperatura", "ph"])
        for i in range(n):
            horario = inicio + timedelta(minutes=5 * i)
            temp = anomalias_temp.get(i, random.gauss(SETPOINT, 0.25))
            ph = anomalias_ph.get(i, random.gauss(SETPOINT_PH, 0.08))
            escritor.writerow(
                [horario.strftime("%Y-%m-%d %H:%M"), round(temp, 2), round(ph, 2)]
            )


def valor_fisicamente_valido(nome_coluna, valor):
    """Confere se `valor` esta dentro da faixa fisicamente possivel para `nome_coluna`.

    Protege contra dado corrompido que ainda assim e um numero valido para o
    conversor (ex.: um sensor de temperatura reportando -500 por falha
    eletrica, ou um pH de 20, impossivel na escala real de 0 a 14). Colunas
    sem faixa cadastrada em LIMITES_FISICOS nao sao restringidas.
    """
    faixa = LIMITES_FISICOS.get(nome_coluna)
    if faixa is None:
        return True
    minimo, maximo = faixa
    return minimo <= valor <= maximo


def ler_coluna(caminho, nome_coluna, conversor=float):
    """Le uma coluna do CSV de forma generica.

    Devolve duas listas (horarios, valores) com os pares validos de
    'timestamp' e `nome_coluna`. Linhas com dado invalido ou ausente, ou com
    valor fora da faixa fisicamente possivel para a coluna (ex.: temperatura
    abaixo do zero absoluto, pH fora de 0-14), sao ignoradas (com aviso no
    terminal) em vez de interromper a leitura ou contaminar a analise com
    dado corrompido.
    """
    horarios, valores = [], []
    try:
        with open(caminho, encoding="utf-8") as f:
            for linha in csv.DictReader(f):
                try:
                    horario = datetime.strptime(linha["timestamp"], "%Y-%m-%d %H:%M")
                    valor = conversor(linha[nome_coluna])
                except (ValueError, KeyError):
                    print(f"Linha ignorada (dado invalido em '{nome_coluna}'): {linha}")
                    continue
                if not valor_fisicamente_valido(nome_coluna, valor):
                    print(f"Linha ignorada (valor fora da faixa fisica de '{nome_coluna}'): {linha}")
                    continue
                horarios.append(horario)
                valores.append(valor)
    except FileNotFoundError:
        print(f"Arquivo '{caminho}' nao encontrado. Gerando dados simulados...")
        gerar_dados_simulados(caminho)
        return ler_coluna(caminho, nome_coluna, conversor)
    return horarios, valores


def ler_dados(caminho):
    """Le o CSV e devolve duas listas: horarios e temperaturas.

    Mantido como atalho para a leitura de temperatura; usa ler_coluna por
    baixo dos panos, que e a funcao generica usada tambem para o pH.
    """
    return ler_coluna(caminho, "temperatura", float)


def calcular_limites(valores):
    """Limites de controle estatistico: media +/- 3 desvios padrao.

    Usa a mediana e o desvio sem os pontos mais extremos para que as
    proprias anomalias nao 'abram' os limites. Se sobrarem poucos pontos
    "normais" (ex.: muitos outliers proximos entre si, ou poucas leituras
    no total), usa todos os valores para nao quebrar com StatisticsError.
    """
    if len(valores) < MIN_LEITURAS:
        raise ValueError(
            f"calcular_limites precisa de pelo menos {MIN_LEITURAS} leituras "
            "para calcular limites de controle."
        )

    centro = statistics.median(valores)
    normais = [v for v in valores if abs(v - centro) < 1.5]
    if len(normais) < 2:
        normais = valores

    media = statistics.mean(normais)
    desvio = statistics.stdev(normais)
    if desvio == 0:
        desvio = 1e-6

    return media, media - 3 * desvio, media + 3 * desvio


def detectar_anomalias(horarios, valores, lic, lsc):
    """Devolve uma lista de (horario, valor) fora dos limites."""
    return [(h, v) for h, v in zip(horarios, valores) if v < lic or v > lsc]


def plotar(horarios, valores, media, lic, lsc, anomalias, titulo, unidade, nome_arquivo, cor="#1f6feb"):
    """Gera um grafico de controle para uma variavel de processo.

    Generica o suficiente para qualquer variavel (temperatura, pH, etc.):
    `titulo` e `unidade` configuram os rotulos e `nome_arquivo` o PNG de saida,
    para nao duplicar a funcao a cada nova variavel monitorada.
    """
    plt.figure(figsize=(12, 5))
    plt.plot(horarios, valores, color=cor, linewidth=1, label=titulo)
    plt.axhline(media, color="gray", linestyle="--", linewidth=1, label=f"Media ({media:.2f} {unidade})")
    plt.axhline(lsc, color="#d1242f", linestyle=":", label=f"Limite superior ({lsc:.2f} {unidade})")
    plt.axhline(lic, color="#d1242f", linestyle=":", label=f"Limite inferior ({lic:.2f} {unidade})")
    if anomalias:
        ah, av = zip(*anomalias)
        plt.scatter(ah, av, color="#d1242f", s=60, zorder=5, label="Anomalia")
    plt.title(f"Monitor de Processo - {titulo} do Biorreator (24h)")
    plt.xlabel("Horario")
    plt.ylabel(f"{titulo} ({unidade})")
    plt.legend(loc="lower right", fontsize=8)
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(nome_arquivo, dpi=150)
    print(f"Grafico salvo em {nome_arquivo}")


def main() -> int:
    horarios, temperaturas = ler_coluna(ARQUIVO_DADOS, "temperatura", float)
    horarios_ph, phs = ler_coluna(ARQUIVO_DADOS, "ph", float)
    for serie, valores in (("temperatura", temperaturas), ("pH", phs)):
        if len(valores) < MIN_LEITURAS:
            print(
                f"A série de {serie} precisa de pelo menos {MIN_LEITURAS} leituras válidas. "
                f"O total encontrado foi {len(valores)}.",
                file=sys.stderr,
            )
            return 1

    media, lic, lsc = calcular_limites(temperaturas)
    anomalias = detectar_anomalias(horarios, temperaturas, lic, lsc)

    print(f"\nLeituras analisadas: {len(temperaturas)}")
    print(f"Media: {media:.2f} C | Limites: {lic:.2f} a {lsc:.2f} C")
    print(f"Anomalias encontradas: {len(anomalias)}")
    for h, v in anomalias:
        print(f"  * {h:%H:%M} -> {v:.2f} C")

    media_ph, lic_ph, lsc_ph = calcular_limites(phs)
    anomalias_ph = detectar_anomalias(horarios_ph, phs, lic_ph, lsc_ph)

    print(f"\npH analisado: {len(phs)} leituras")
    print(f"Media pH: {media_ph:.2f} | Limites: {lic_ph:.2f} a {lsc_ph:.2f}")
    print(f"Anomalias de pH encontradas: {len(anomalias_ph)}")
    for h, v in anomalias_ph:
        print(f"  * {h:%H:%M} -> pH {v:.2f}")

    plotar(horarios, temperaturas, media, lic, lsc, anomalias,
           titulo="Temperatura", unidade="C", nome_arquivo="grafico_monitor.png")
    plotar(horarios_ph, phs, media_ph, lic_ph, lsc_ph, anomalias_ph,
           titulo="pH", unidade="pH", nome_arquivo="grafico_ph.png", cor="#8250df")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
