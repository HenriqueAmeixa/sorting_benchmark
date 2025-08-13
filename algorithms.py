"""
Implementações de algoritmos de ordenação usadas no benchmark.

Algoritmos:
- Insertion Sort
- Selection Sort
- Merge Sort
- Quick Sort (pivô aleatório, iterativo, in-place)
"""
from __future__ import annotations
from typing import List, Dict, Callable, Tuple
import random

def insertion_sort(arr: List[int]) -> List[int]:
    a = arr[:]
    for i in range(1, len(a)):
        chave = a[i]
        j = i - 1
        while j >= 0 and a[j] > chave:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = chave
    return a

def selection_sort(arr: List[int]) -> List[int]:
    a = arr[:]
    n = len(a)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if a[j] < a[min_idx]:
                min_idx = j
        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
    return a

def _merge(left: List[int], right: List[int]) -> List[int]:
    i = j = 0
    out: List[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    if i < len(left):
        out.extend(left[i:])
    if j < len(right):
        out.extend(right[j:])
    return out

def merge_sort(arr: List[int]) -> List[int]:
    if len(arr) <= 1:
        return arr[:]
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)

def quick_sort(arr: List[int]) -> List[int]:
    """Quicksort iterativo com pivô aleatório (partição de Lomuto)."""
    a = arr[:]
    if len(a) <= 1:
        return a
    stack: List[tuple[int, int]] = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        p = random.randint(lo, hi)
        a[hi], a[p] = a[p], a[hi]
        pivot = a[hi]
        i = lo
        for j in range(lo, hi):
            if a[j] <= pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        left = (lo, i - 1)
        right = (i + 1, hi)
        # empilha a maior partição primeiro para manter a pilha mais rasa
        if left[1] - left[0] > right[1] - right[0]:
            stack.append(left); stack.append(right)
        else:
            stack.append(right); stack.append(left)
    return a

# Mapa “público” de algoritmos disponíveis
ALGORITHMS: Dict[str, Callable[[List[int]], List[int]]] = {
    "Insertion Sort": insertion_sort,
    "Selection Sort": selection_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}
