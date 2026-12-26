"""Investimento, caixa e dívida das cinco empresas, dos balanços na SEC (D68).

Uso: python lab_ia/src/financiamento.py
Os JSON brutos ficam em data/lab_ia/raw/sec, fora do git. A tabela traz o número do documento de origem.
"""
import json
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import RAIZ  # noqa: E402

SEC = RAIZ / "data" / "lab_ia" / "raw" / "sec"
URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{}.json"
IMOB, OPER = "PaymentsToAcquirePropertyPlantAndEquipment", "NetCashProvidedByUsedInOperatingActivities"
LP = ("LongTermDebtCurrent", "LongTermDebtNoncurrent")
EMPRESAS = {
    "Alphabet": ("0001652044", IMOB, LP, "09-30"),
    "Amazon": ("0001018724", "PaymentsToAcquireProductiveAssets", LP, "09-30"),
    "Meta": ("0001326801", IMOB, LP, "09-30"),
    "Microsoft": ("0000789019", IMOB, LP, "09-30"),
    "Oracle": ("0001341439", IMOB, ("NotesPayableCurrent", "LongTermNotesAndLoans"), "08-31"),
}
ANOS = (2024, 2025, 2026)


def baixar() -> None:
    SEC.mkdir(parents=True, exist_ok=True)
    for cik, *_ in EMPRESAS.values():
        destino = SEC / f"{cik}.json"
        if not destino.exists():
            req = urllib.request.Request(URL.format(cik), headers={"User-Agent": "research script (academic)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                destino.write_bytes(r.read())


def _fatos(usgaap: dict, conta: str) -> list[dict]:
    return usgaap.get(conta, {}).get("units", {}).get("USD", [])


def _ultimo(fatos: list[dict]) -> dict | None:
    """Versão mais recente do mesmo número, por data de arquivamento."""
    return max(fatos, key=lambda f: (f["filed"], f["accn"])) if fatos else None


def doze_meses(usgaap: dict, conta: str, fim: str) -> tuple[float, str]:
    """Soma dos 12 meses até `fim`: direta, ou ano fiscal anterior + acumulado - acumulado do ano anterior."""
    fatos, f = _fatos(usgaap, conta), date.fromisoformat(fim)
    ini = f.replace(year=f.year - 1) + timedelta(days=1)

    def busca(inicio, final):
        def perto(a, b):
            return abs((date.fromisoformat(a) - b).days) <= 1
        return _ultimo([x for x in fatos if perto(x["start"], inicio) and perto(x["end"], final)])
    direto = busca(ini, f)
    if direto:
        return direto["val"], direto["accn"]
    for x in sorted((x for x in fatos if x["end"] == fim), key=lambda x: x["start"]):
        a = date.fromisoformat(x["start"])
        atual = busca(a, f)
        ano = busca(a.replace(year=a.year - 1), a - timedelta(days=1))
        antes = busca(a.replace(year=a.year - 1), f.replace(year=f.year - 1))
        if atual and ano and antes:
            return atual["val"] + ano["val"] - antes["val"], "; ".join(z["accn"] for z in (atual, ano, antes))
    raise ValueError(f"{conta}: sem 12 meses até {fim}")


def divida(usgaap: dict, contas: tuple[str, str], fim: str) -> tuple[float, bool, str]:
    """Parcela corrente + não corrente. O segundo valor diz se a corrente foi informada."""
    corrente, longa = (_ultimo([x for x in _fatos(usgaap, c) if x["end"] == fim]) for c in contas)
    if longa is None:
        raise ValueError(f"{contas[1]}: sem saldo em {fim}")
    docs = "; ".join(sorted({x["accn"] for x in (corrente, longa) if x}))
    return longa["val"] + (corrente["val"] if corrente else 0), corrente is not None, docs


def main() -> None:
    baixar()
    linhas = []
    for nome, (cik, conta, contas_div, dia) in EMPRESAS.items():
        g = json.loads((SEC / f"{cik}.json").read_text(encoding="utf-8"))["facts"]["us-gaap"]
        for ano in ANOS:
            fim = f"{ano}-{dia}"
            inv, d1 = doze_meses(g, conta, fim)
            cx, d2 = doze_meses(g, OPER, fim)
            dv, informada, d3 = divida(g, contas_div, fim)
            linhas.append({"empresa": nome, "fim": fim, "investimento_12m": inv / 1e9, "caixa_operacional_12m": cx / 1e9,
                           "divida_longo_prazo": dv / 1e9, "corrente_informada": informada,
                           "documentos": "; ".join(sorted(set("; ".join((d1, d2, d3)).split("; "))))})
    tab = pd.DataFrame(linhas)
    tab.to_csv(RAIZ / "lab_ia" / "reports" / "fase4_financiamento.csv", index=False, float_format="%.3f", lineterminator="\n")
    print(tab.drop(columns="documentos").to_string())
    s = tab.assign(ano=tab["fim"].str[:4]).groupby("ano")[["investimento_12m", "caixa_operacional_12m", "divida_longo_prazo"]].sum()
    print(s.assign(razao=s["investimento_12m"] / s["caixa_operacional_12m"]).to_string())


if __name__ == "__main__":
    main()
