"""
Geração de vetores de entrada e execução de benchmarks.

- Gera os MESMOS vetores por tamanho/ensaio para todos os algoritmos (justo).
- Mede tempo médio por tamanho.
- Valida corretude comparando com sorted().
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple
import random
import time

import pandas as pd

# ----------------- Distribuições de entrada ----------------- #

def gen_random(n: int, value_range: Tuple[int, int]) -> List[int]:
    lo, hi = value_range
    return [random.randint(lo, hi) for _ in range(n)]

def gen_sorted(n: int, value_range: Tuple[int, int]) -> List[int]:
    return sorted(gen_random(n, value_range))

def gen_reversed(n: int, value_range: Tuple[int, int]) -> List[int]:
    return sorted(gen_random(n, value_range), reverse=True)

def gen_nearly_sorted(n: int, value_range: Tuple[int, int], swaps: int | None = None) -> List[int]:
    if swaps is None:
        swaps = max(1, n // 20)  # ~5%
    # começa ordenado
    a = list(range(n))
    lo, hi = value_range
    # mapeia para o range solicitado, garantindo ordem inicial
    if hi - lo >= n:
        a = [lo + i for i in a]
    else:
        a = sorted([random.randint(lo, hi) for _ in a])
    for _ in range(swaps):
        i, j = random.randrange(n), random.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a

def gen_many_duplicates(n: int, value_range: Tuple[int, int], unique_frac: float = 0.05) -> List[int]:
    k = max(1, int(n * unique_frac))
    lo, hi = value_range
    domain = [random.randint(lo, hi) for _ in range(k)]
    return [random.choice(domain) for _ in range(n)]

DISTRIBUTIONS: Dict[str, Callable[[int, Tuple[int, int]], List[int]]] = {
    "random": gen_random,
    "sorted": gen_sorted,
    "reversed": gen_reversed,
    "nearly_sorted": gen_nearly_sorted,
    "many_duplicates": gen_many_duplicates,
}

# ----------------- Config & helpers ----------------- #

@dataclass
class BenchmarkConfig:
    sizes: List[int]
    trials_per_size: int = 3
    seed: int = 123
    value_range: Tuple[int, int] = (0, 1_000_000)
    distribution: str = "random"

def _timed(func: Callable[[List[int]], List[int]], data: List[int]) -> tuple[float, List[int]]:
    start = time.perf_counter()
    out = func(data)
    end = time.perf_counter()
    return end - start, out

# ----------------- API principal ----------------- #

def run_benchmark(
    cfg: BenchmarkConfig,
    algorithms: Dict[str, Callable[[List[int]], List[int]]],
) -> pd.DataFrame:
    """
    Executa o benchmark e retorna um DataFrame com:
      algorithm, n, trials, avg_time_seconds, distribution
    """
    if cfg.distribution not in DISTRIBUTIONS:
        raise ValueError(f"Distribuição inválida: {cfg.distribution}. Opções: {list(DISTRIBUTIONS)}")
    random.seed(cfg.seed)

    gen = DISTRIBUTIONS[cfg.distribution]
    rows = []

    for n in cfg.sizes:
        # pré-gerar datasets para este tamanho (um por tentativa)
        datasets = [gen(n, cfg.value_range) for _ in range(cfg.trials_per_size)]
        for algo_name, algo in algorithms.items():
            total = 0.0
            for t in range(cfg.trials_per_size):
                arr = datasets[t]
                dt, out = _timed(algo, arr)
                # validação de corretude
                if out != sorted(arr):
                    raise AssertionError(f"{algo_name} incorreto para n={n} (tentativa {t}).")
                total += dt
            rows.append({
                "algorithm": algo_name,
                "n": n,
                "trials": cfg.trials_per_size,
                "avg_time_seconds": total / cfg.trials_per_size,
                "distribution": cfg.distribution,
            })

    return pd.DataFrame(rows)
