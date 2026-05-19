"""Реалізація трьох алгоритмів пошуку підрядка.

Модуль містить три класичні алгоритми пошуку входження підрядка
(pattern) у текст (text):

* Боєра-Мура (Boyer-Moore) — евристика «поганого символу».
* Кнута-Морріса-Пратта (KMP) — побудова префікс-функції.
* Рабіна-Карпа (Rabin-Karp) — поліноміальне rolling-hash порівняння.

Усі функції повертають індекс першого входження підрядка або -1,
якщо підрядок не знайдено.
"""

from __future__ import annotations


def boyer_moore_search(text: str, pattern: str) -> int:
    """Пошук підрядка алгоритмом Боєра-Мура (bad character heuristic)."""
    n = len(text)
    m = len(pattern)

    if m == 0:
        return 0
    if m > n:
        return -1

    bad_char: dict[str, int] = {ch: i for i, ch in enumerate(pattern)}

    shift = 0
    while shift <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[shift + j]:
            j -= 1
        if j < 0:
            return shift
        bad_char_shift = j - bad_char.get(text[shift + j], -1)
        shift += max(1, bad_char_shift)

    return -1


def _compute_lps(pattern: str) -> list[int]:
    """Обчислення масиву longest-proper-prefix-suffix для KMP."""
    m = len(pattern)
    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps


def kmp_search(text: str, pattern: str) -> int:
    """Пошук підрядка алгоритмом Кнута-Морріса-Пратта."""
    n = len(text)
    m = len(pattern)

    if m == 0:
        return 0
    if m > n:
        return -1

    lps = _compute_lps(pattern)

    i = j = 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
            if j == m:
                return i - j
        else:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return -1


def rabin_karp_search(text: str, pattern: str, base: int = 256, prime: int = 101) -> int:
    """Пошук підрядка алгоритмом Рабіна-Карпа (rolling hash)."""
    n = len(text)
    m = len(pattern)

    if m == 0:
        return 0
    if m > n:
        return -1

    high_order = pow(base, m - 1, prime)
    pattern_hash = 0
    window_hash = 0

    for i in range(m):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % prime
        window_hash = (base * window_hash + ord(text[i])) % prime

    for i in range(n - m + 1):
        if pattern_hash == window_hash and text[i : i + m] == pattern:
            return i
        if i < n - m:
            window_hash = (
                base * (window_hash - ord(text[i]) * high_order) + ord(text[i + m])
            ) % prime
            if window_hash < 0:
                window_hash += prime

    return -1


ALGORITHMS = {
    "Боєра-Мура": boyer_moore_search,
    "Кнута-Морріса-Пратта": kmp_search,
    "Рабіна-Карпа": rabin_karp_search,
}


if __name__ == "__main__":
    sample_text = "abracadabra-abracadabra"
    for name, func in ALGORITHMS.items():
        print(f"{name}: {func(sample_text, 'cad')}")
