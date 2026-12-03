"""Testes para a logica pura de monitor.py (limites de controle e deteccao de anomalias)."""

from datetime import datetime, timedelta

from monitor import calcular_limites, detectar_anomalias


def test_calcular_limites_ignora_outliers_no_calculo_da_media():
    valores = [37.0, 37.1, 36.9, 37.05, 36.95, 39.5, 34.6]
    media, lic, lsc = calcular_limites(valores)

    assert lic < media < lsc
    assert 36.8 < media < 37.2


def test_detectar_anomalias_marca_pontos_fora_dos_limites():
    inicio = datetime(2026, 1, 1)
    horarios = [inicio + timedelta(minutes=5 * i) for i in range(5)]
    valores = [37.0, 37.1, 50.0, 36.9, 10.0]

    _, lic, lsc = calcular_limites([37.0, 37.1, 36.9])
    anomalias = detectar_anomalias(horarios, valores, lic, lsc)

    assert len(anomalias) == 2
    assert anomalias[0][1] == 50.0
    assert anomalias[1][1] == 10.0


def test_detectar_anomalias_sem_anomalias_retorna_lista_vazia():
    inicio = datetime(2026, 1, 1)
    horarios = [inicio + timedelta(minutes=5 * i) for i in range(3)]
    valores = [37.0, 37.1, 36.9]

    _, lic, lsc = calcular_limites(valores)
    anomalias = detectar_anomalias(horarios, valores, lic, lsc)

    assert anomalias == []
