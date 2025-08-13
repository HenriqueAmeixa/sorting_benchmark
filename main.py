"""
Orquestrador do estudo comparativo:
- Carrega algoritmos
- Lê argumentos de linha de comando
- Executa benchmark usando os MESMOS vetores entre algoritmos
- Salva CSV e gráficos
"""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

from algorithms import ALGORITHMS
from benchmark import BenchmarkConfig, run_benchmark
from plotting import plot_linear, plot_loglog

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Benchmark de algoritmos de ordenação")
    p.add_argument("--sizes", type=str,
                   default="100,200,400,800,1600,3200,6400",
                   help="Tamanhos separados por vírgula (ex.: 100,200,400)")
    p.add_argument("--trials", type=int, default=3, help="Tentativas por tamanho (média)")
    p.add_argument("--seed", type=int, default=123, help="Seed do gerador pseudoaleatório")
    p.add_argument("--dist", type=str, default="random",
                   choices=["random", "sorted", "reversed", "nearly_sorted", "many_duplicates"],
                   help="Distribuição dos dados de entrada")
    p.add_argument("--out-dir", type=str, default="outputs",
                   help="Diretório de saída para CSV e PNGs")
    p.add_argument("--out-prefix", type=str, default="resultados",
                   help="Prefixo dos arquivos (sem extensão)")
    p.add_argument("--no-insertion", action="store_true", help="Remove Insertion Sort")
    p.add_argument("--no-selection", action="store_true", help="Remove Selection Sort")
    return p.parse_args()

def main() -> None:
    args = parse_args()
    sizes = [int(s.strip()) for s in args.sizes.split(",") if s.strip()]

    # Seleciona algoritmos dinamicamente
    algorithms = dict(ALGORITHMS)
    if args.no_insertion:
        algorithms.pop("Insertion Sort", None)
    if args.no_selection:
        algorithms.pop("Selection Sort", None)

    cfg = BenchmarkConfig(
        sizes=sizes,
        trials_per_size=args.trials,
        seed=args.seed,
        distribution=args.dist,
    )

    df = run_benchmark(cfg, algorithms)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    csv_path = out_dir / f"{args.out_prefix}_benchmark.csv"
    df.to_csv(csv_path, index=False)
    print(f"[OK] CSV salvo em: {csv_path}")

    linear_png = out_dir / f"{args.out_prefix}_linear.png"
    loglog_png = out_dir / f"{args.out_prefix}_loglog.png"
    plot_linear(df, linear_png)
    plot_loglog(df, loglog_png)
    print(f"[OK] Gráficos salvos em: {linear_png} e {loglog_png}")

    # Resumo no console
    pivot = (df.pivot_table(index="n", columns="algorithm", values="avg_time_seconds", aggfunc="first")
               .sort_index())
    print("\n--- Tempo médio (s) por n ---")
    print(pivot.to_string(float_format=lambda v: f"{v:.6f}"))

if __name__ == "__main__":
    main()
