"""
Rotinas de plotagem (linear e log-log) para os resultados do benchmark.
"""
from __future__ import annotations
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

def plot_linear(df: pd.DataFrame, out_path: str | Path) -> None:
    out_path = Path(out_path)
    plt.figure()
    for name in df["algorithm"].unique():
        sub = df[df["algorithm"] == name].sort_values("n")
        plt.plot(sub["n"], sub["avg_time_seconds"], marker="o", label=name)
    plt.xlabel("Tamanho do vetor (n)")
    plt.ylabel("Tempo médio (s)")
    plt.title(f"Comparativo de ordenação ({df['distribution'].iloc[0]})")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()

def plot_loglog(df: pd.DataFrame, out_path: str | Path) -> None:
    out_path = Path(out_path)
    plt.figure()
    for name in df["algorithm"].unique():
        sub = df[df["algorithm"] == name].sort_values("n")
        plt.plot(sub["n"], sub["avg_time_seconds"], marker="o", label=name)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Tamanho do vetor (n) [log]")
    plt.ylabel("Tempo médio (s) [log]")
    plt.title(f"Comparativo (escala log-log) ({df['distribution'].iloc[0]})")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()
