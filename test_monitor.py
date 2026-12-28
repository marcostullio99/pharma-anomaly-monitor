"""Testes dos cálculos, da leitura do CSV e da demonstração do monitor."""

import csv
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from monitor import calcular_limites, detectar_anomalias, ler_coluna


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


def test_calcular_limites_usa_todos_os_valores_quando_poucos_sao_normais():
    """Quando quase todos os pontos ficam longe da mediana (poucos "normais"),
    calcular_limites nao deve quebrar: ele cai de volta para todos os valores
    em vez de tentar calcular um desvio padrao com um unico ponto."""
    valores = [10.0, 50.0, 90.0]
    media, lic, lsc = calcular_limites(valores)

    assert lic < media < lsc


def test_calcular_limites_com_valores_identicos_nao_gera_limites_colados():
    """Com leituras identicas, o desvio padrao e zero; os limites nao podem
    ficar colados na media, senao qualquer variacao minima viraria anomalia."""
    valores = [37.0, 37.0, 37.0, 37.0]
    media, lic, lsc = calcular_limites(valores)

    assert lic < media < lsc


def test_calcular_limites_com_menos_de_duas_leituras_levanta_erro_claro():
    with pytest.raises(ValueError):
        calcular_limites([37.0])


def test_ler_coluna_generico_le_e_ignora_linhas_invalidas(tmp_path, capsys):
    """ler_coluna deve ler qualquer coluna do CSV (nao so temperatura) e
    ignorar, com aviso, linhas onde aquela coluna especifica nao e valida."""
    caminho = tmp_path / "dados.csv"
    caminho.write_text(
        "timestamp,temperatura,ph\n"
        "2026-01-01 00:00,37.0,7.0\n"
        "2026-01-01 00:05,ruim,7.1\n"
        "2026-01-01 00:10,37.2,ruim\n",
        encoding="utf-8",
    )

    horarios, valores = ler_coluna(str(caminho), "ph", float)

    assert valores == [7.0, 7.1]
    assert len(horarios) == 2
    assert "invalido" in capsys.readouterr().out


def test_ler_coluna_preserva_temperatura_quando_falta_ph(tmp_path, capsys):
    caminho = tmp_path / "dados.csv"
    caminho.write_text(
        "timestamp,temperatura,ph\n"
        "2026-01-01 08:00,37.0,7.0\n"
        "2026-01-01 08:05,37.1\n"
        "2026-01-01 08:10,37.2,7.2\n",
        encoding="utf-8",
    )

    _, temperaturas = ler_coluna(caminho, "temperatura")
    horarios, phs = ler_coluna(caminho, "ph")

    assert temperaturas == [37.0, 37.1, 37.2]
    assert horarios == [datetime(2026, 1, 1, 8), datetime(2026, 1, 1, 8, 10)]
    assert phs == [7.0, 7.2]
    assert "dado invalido em 'ph'" in capsys.readouterr().out


def test_ler_coluna_ignora_linha_sem_timestamp_no_fim(tmp_path, capsys):
    caminho = tmp_path / "dados.csv"
    caminho.write_text(
        "temperatura,ph,timestamp\n"
        "37.0,7.0,2026-01-01 08:00\n"
        "37.1,7.1\n"
        "37.2,7.2,2026-01-01 08:10\n",
        encoding="utf-8",
    )

    horarios, temperaturas = ler_coluna(caminho, "temperatura")

    assert horarios == [datetime(2026, 1, 1, 8), datetime(2026, 1, 1, 8, 10)]
    assert temperaturas == [37.0, 37.2]
    assert "dado invalido em 'temperatura'" in capsys.readouterr().out


def test_ler_coluna_rejeita_valores_fora_da_faixa_fisica(tmp_path, capsys):
    """ler_coluna deve rejeitar valores que sao numeros validos mas
    fisicamente impossiveis (ex.: temperatura abaixo do zero absoluto,
    pH fora da escala 0-14), em vez de deixar dado corrompido contaminar
    a analise."""
    caminho = tmp_path / "dados_corrompidos.csv"
    caminho.write_text(
        "timestamp,temperatura,ph\n"
        "2026-01-01 00:00,37.0,7.0\n"
        "2026-01-01 00:05,-500.0,7.1\n"
        "2026-01-01 00:10,37.2,20.0\n",
        encoding="utf-8",
    )

    _, temperaturas = ler_coluna(str(caminho), "temperatura", float)
    _, phs = ler_coluna(str(caminho), "ph", float)

    assert temperaturas == [37.0, 37.2]
    assert phs == [7.0, 7.1]
    assert "fora da faixa fisica" in capsys.readouterr().out


def test_demonstracao_gera_csv_e_graficos_em_uma_pasta_vazia(tmp_path, monkeypatch):
    monkeypatch.setenv("MPLBACKEND", "Agg")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    script = Path(__file__).resolve().with_name("monitor.py")

    resultado = subprocess.run(
        [sys.executable, str(script)],
        cwd=tmp_path,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        check=False,
        timeout=45,
    )

    assert resultado.returncode == 0, resultado.stdout
    assert "Anomalias encontradas: 4" in resultado.stdout.splitlines()

    with (tmp_path / "dados_biorreator.csv").open(encoding="utf-8", newline="") as arquivo:
        registros = csv.DictReader(arquivo)
        assert registros.fieldnames == ["timestamp", "temperatura", "ph"]
        assert sum(1 for _ in registros) == 288

    for nome in ("grafico_monitor.png", "grafico_ph.png"):
        with (tmp_path / nome).open("rb") as grafico:
            assert grafico.read(8) == b"\x89PNG\r\n\x1a\n", nome
