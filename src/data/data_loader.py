"""Acquisition et nettoyage des prix depuis Yahoo Finance."""

from pathlib import Path

import pandas as pd
import yfinance as yf

SAMPLE_PATH = Path(__file__).with_name("sample_prices.csv")


def download_prices(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    """Télécharge le cours de clôture de chaque ticker (Close, auto_adjust=False).

    Renvoie un DataFrame : index = dates triées sans fuseau horaire, une colonne par ticker.
    Lève ValueError si une série est indisponible.
    """
    series = []
    for ticker in tickers:
        try:
            history = yf.Ticker(ticker).history(start=start, end=end, auto_adjust=False)
        except Exception as exc:
            raise ValueError(f"Téléchargement impossible pour {ticker} : {exc}") from exc
        if history.empty or "Close" not in history.columns:
            raise ValueError(f"Aucune donnée disponible pour {ticker}")
        close = history["Close"].astype(float)
        close.index = pd.to_datetime(close.index).tz_localize(None).normalize()
        close.name = ticker
        series.append(close)
    return pd.concat(series, axis=1).sort_index()


def clean_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Rend les séries comparables sur les mêmes dates.

    Trie les dates, garde la dernière valeur en cas de doublon, supprime les dates
    où une série manque (pas d'interpolation) et les prix non strictement positifs.
    Lève ValueError s'il ne reste aucune date.
    """
    cleaned = prices.sort_index(kind="stable")
    cleaned = cleaned[~cleaned.index.duplicated(keep="last")]
    cleaned = cleaned.dropna(how="any")
    cleaned = cleaned[(cleaned > 0).all(axis=1)]
    if cleaned.empty:
        raise ValueError("Aucune date commune exploitable entre les séries")
    return cleaned


def load_sample_prices(tickers: list[str]) -> pd.DataFrame:
    """Charge l'échantillon hors ligne (prix figés, pas des données en direct)."""
    sample = pd.read_csv(SAMPLE_PATH, index_col=0, parse_dates=True)
    missing = [ticker for ticker in tickers if ticker not in sample.columns]
    if missing:
        raise ValueError(f"Tickers absents de l'échantillon : {missing}")
    return sample[tickers]


def load_market_data(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    """Télécharge puis nettoie les prix ; repli sur l'échantillon si Yahoo échoue.

    prices.attrs["source"] vaut "live" (Yahoo Finance) ou "sample" (échantillon figé).
    """
    try:
        prices = clean_prices(download_prices(tickers, start, end))
        source = "live"
    except ValueError:
        prices = clean_prices(load_sample_prices(tickers))
        source = "sample"
    prices.attrs["source"] = source
    return prices
