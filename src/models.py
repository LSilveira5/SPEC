"""Modelo ingenuo, logits e Random Forest (SPEC secao 5; D15, D16, D21 a D23).

Um modelo e um callable (treino, teste) -> probabilidades. Depois de cada chamada,
LogitModel expoe `converged_`, `separated_`, `separation_` e `fit_`.
"""

from __future__ import annotations

import warnings
from itertools import product

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression


def naive_model(train: pd.DataFrame, test: pd.DataFrame) -> np.ndarray:
    """Proporcao de y=1 no treino (D16)."""
    return np.full(len(test), float(train["y"].mean()))


def separation(z: np.ndarray, y: np.ndarray) -> str:
    """'completa', 'quase' ou 'nao', por programacao linear (Albert e Anderson, 1984).

    Completa: algum hiperplano deixa todas as observacoes estritamente do lado certo.
    Quase: nenhuma do lado errado e ao menos uma estritamente do lado certo. Nos dois
    casos a maxima verossimilhanca nao existe. `z` deve estar padronizada.
    """
    m = np.where(y == 1, 1.0, -1.0)[:, None] * np.column_stack([np.ones(len(z)), z])
    k = m.shape[1]
    # Maximiza a menor margem t, com coeficientes em [-1, 1].
    r = linprog(np.r_[np.zeros(k), -1.0], A_ub=np.column_stack([-m, np.ones(len(m))]),
                b_ub=np.zeros(len(m)), bounds=[(-1, 1)] * k + [(None, None)], method="highs")
    if r.status != 0:
        raise RuntimeError(f"teste de separacao falhou: {r.message}")
    if -r.fun > 1e-6:
        return "completa"
    # Maximiza a soma das margens, sem nenhuma negativa.
    r = linprog(-m.sum(axis=0), A_ub=-m, b_ub=np.zeros(len(m)), bounds=[(-1, 1)] * k, method="highs")
    if r.status != 0:
        raise RuntimeError(f"teste de separacao falhou: {r.message}")
    return "quase" if (m @ r.x).max() > 1e-4 else "nao"


class LogitFit:
    """Logit de maxima verossimilhanca, sem penalizacao, com padronizacao do proprio treino."""

    def __init__(self, train: pd.DataFrame, features: list):
        self.features = list(features)
        x, y = train[self.features].astype(float), train["y"].to_numpy(dtype=float)
        if len(np.unique(y)) != 2:
            raise ValueError(f"treino com uma so classe de y ({np.unique(y).tolist()}, n={len(y)}): "
                             "o logit nao pode ser ajustado")
        self.mean_, self.scale_ = x.mean(), x.std(ddof=0)
        if not (self.scale_ > 0).all():
            raise ValueError(f"variavel constante no treino: {list(self.scale_.index[~(self.scale_ > 0)])}")
        z = self._z(x)
        # alpha=0 desliga a penalizacao no scikit-learn 1.10 (C e penalty estao obsoletos).
        modelo = LogisticRegression(alpha=0.0, solver="lbfgs", tol=1e-8, max_iter=5000)
        with warnings.catch_warnings(record=True) as avisos:
            warnings.simplefilter("always")
            modelo.fit(z, y)
        self.converged_ = not any(issubclass(a.category, ConvergenceWarning) for a in avisos)
        for a in avisos:
            if not issubclass(a.category, ConvergenceWarning):
                warnings.warn_explicit(a.message, a.category, a.filename, a.lineno)
        self.coef_, self.intercept_ = modelo.coef_.ravel(), float(modelo.intercept_[0])
        self.separation_ = separation(z, y)
        self.separated_ = self.separation_ != "nao"

    def _z(self, x: pd.DataFrame) -> np.ndarray:
        return ((x[self.features] - self.mean_) / self.scale_).to_numpy(dtype=float)

    def predict_proba1(self, test: pd.DataFrame) -> np.ndarray:
        eta = self.intercept_ + (self._z(test) * self.coef_).sum(axis=1)
        return 1 / (1 + np.exp(-np.clip(eta, -700, 700)))


def fit_logit(train: pd.DataFrame, features: list) -> LogitFit:
    return LogitFit(train, features)


def limites_winsor(train: pd.DataFrame, features: list) -> pd.DataFrame:
    """Quantis de 1% e 99% do treino (D21)."""
    return train[features].quantile([.01, .99])


def winsorizar(df: pd.DataFrame, lim: pd.DataFrame) -> pd.DataFrame:
    return df.assign(**df[list(lim.columns)].clip(lim.loc[.01], lim.loc[.99], axis=1))


class LogitModel:
    def __init__(self, features: list, winsor: bool = False):
        self.features, self.winsor = list(features), winsor

    def __call__(self, train: pd.DataFrame, test: pd.DataFrame) -> np.ndarray:
        if self.winsor:
            lim = limites_winsor(train, self.features)
            train, test = winsorizar(train, lim), winsorizar(test, lim)
        self.fit_ = fit_logit(train, self.features)
        self.converged_, self.separated_ = self.fit_.converged_, self.fit_.separated_
        self.separation_ = self.fit_.separation_
        return self.fit_.predict_proba1(test)


def logit_model(features: list, winsor: bool = False) -> LogitModel:
    return LogitModel(features, winsor)


# ---------------------------------------------------------------- Random Forest (D22, D23)

GRADE = [{"min_samples_leaf": f, "max_features": m} for f, m in product([5, 20, 50], [1, 2])]
PARAMS_POUCOS_CASOS = {"min_samples_leaf": 20, "max_features": 2}
MIN_POSITIVOS, ARVORES = 5, 500


class RFFit:
    """Floresta ajustada em um treino. Com winsor, os limites vem desse mesmo treino."""

    def __init__(self, train, features, params, seed, n_estimators, winsor):
        self.features = list(features)
        self.lim_ = limites_winsor(train, self.features) if winsor else None
        y = train["y"].to_numpy(dtype=float)
        self.constante_ = float(y[0]) if len(np.unique(y)) == 1 else None
        if self.constante_ is None:
            self.floresta_ = RandomForestClassifier(n_estimators=n_estimators, random_state=seed, **params)
            self.floresta_.fit(self._x(train), y)

    def _x(self, df: pd.DataFrame) -> np.ndarray:
        d = df[self.features]
        return (d if self.lim_ is None else winsorizar(d, self.lim_)).to_numpy(dtype=float)

    def predict_proba1(self, df: pd.DataFrame) -> np.ndarray:
        if self.constante_ is not None:  # uma so classe: a frequencia do treino
            return np.full(len(df), self.constante_)
        return self.floresta_.predict_proba(self._x(df))[:, 1]


def fit_rf(train, features, params, seed, n_estimators, winsor) -> RFFit:
    return RFFit(train, features, params, seed, n_estimators, winsor)


def inner_splits(panel: pd.DataFrame, end: int, h: int = 2) -> list[tuple[pd.DataFrame, pd.DataFrame]]:
    """Tres blocos sucessivos de 10 anos de calendario ate `end`, cada um com o treino t <= inicio-h."""
    ano = panel["year"]
    return [(panel[ano <= ini - h], panel[ano.between(ini, ini + 9)]) for ini in (end - 29, end - 19, end - 9)]


def select_rf(panel: pd.DataFrame, end: int, features: list, h: int = 2, winsor: bool = False, seed: int = 0,
              n_estimators: int = ARVORES, fit=fit_rf) -> dict:
    """Hiperparametros pelo Brier agregado nas observacoes dos tres blocos internos (D22).

    Bloco sem treino ou sem observacoes nao pode ser previsto e fica de fora, igual para toda a grade.
    """
    blocos = [(t, v) for t, v in inner_splits(panel, end, h) if len(t) and len(v)]
    y = np.concatenate([v["y"].to_numpy(dtype=float) for _, v in blocos]) if blocos else np.array([])
    linhas = []
    for params in GRADE:
        brier = np.nan
        if blocos:
            p = np.concatenate([fit(t, features, dict(params), seed, n_estimators, winsor).predict_proba1(v)
                                for t, v in blocos])
            brier = float(np.mean((p - y) ** 2))
        linhas.append({**params, "brier": brier})
    scores = pd.DataFrame(linhas)
    n_pos = int(y.sum())
    fallback = n_pos < MIN_POSITIVOS
    if fallback:
        params = dict(PARAMS_POUCOS_CASOS)
    else:  # empate (a menos de arredondamento): maior folha, depois menor max_features
        melhores = scores[scores["brier"] <= scores["brier"].min() + 1e-12]
        r = melhores.sort_values(["min_samples_leaf", "max_features"], ascending=[False, True]).iloc[0]
        params = {k: int(r[k]) for k in PARAMS_POUCOS_CASOS}
    return {"params": params, "fallback": fallback, "n_pos_val": n_pos, "scores": scores}


class RFModel:
    """Escolhe hiperparametros so no treino (ate T-h) e ajusta a floresta final em todo o treino."""

    def __init__(self, features, h=2, winsor=False, seed=0, n_estimators=ARVORES):
        self.features, self.h, self.winsor = list(features), h, winsor
        self.seed, self.n_estimators = seed, n_estimators

    def __call__(self, train: pd.DataFrame, test: pd.DataFrame) -> np.ndarray:
        anos = test["year"].unique()
        if len(anos) != 1:
            raise ValueError(f"o teste deve ter um unico ano de origem; recebeu {sorted(anos)}")
        self.last_selection_ = select_rf(train, int(anos[0]) - self.h, self.features, self.h, self.winsor,
                                         self.seed, self.n_estimators)
        return fit_rf(train, self.features, self.last_selection_["params"], self.seed, self.n_estimators,
                      self.winsor).predict_proba1(test)


def rf_model(features: list, h: int = 2, winsor: bool = False, seed: int = 0, n_estimators: int = ARVORES) -> RFModel:
    return RFModel(features, h, winsor, seed, n_estimators)
