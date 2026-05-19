"""Порівняння швидкодії алгоритмів пошуку підрядка.

Сценарій вимірює час виконання алгоритмів Боєра-Мура, Кнута-Морріса-Пратта
та Рабіна-Карпа на двох текстових файлах (`articles/стаття 1.txt` та
`articles/стаття 2.txt`) для двох видів підрядків:

* існуючий — обраний так, щоб реально зустрічатися у тексті;
* вигаданий — гарантовано відсутній у тексті.

Для кожної комбінації (текст, підрядок, алгоритм) виконується `timeit.repeat`
із кількома повторами, потім береться мінімальне значення на ітерацію —
це стандартний підхід для отримання стабільної оцінки.
"""

from __future__ import annotations

import statistics
import timeit
from pathlib import Path

from search_algorithms import ALGORITHMS

ARTICLES_DIR = Path(__file__).parent / "articles"

ARTICLE_FILES = {
    "Стаття 1": ARTICLES_DIR / "стаття 1.txt",
    "Стаття 2": ARTICLES_DIR / "стаття 2.txt",
}

PATTERNS = {
    "Стаття 1": {
        "існуючий": "алгоритм",
        "вигаданий": "квантовий суперкомп'ютер XYZ-9000",
    },
    "Стаття 2": {
        "існуючий": "рекомендаційної системи",
        "вигаданий": "квантовий суперкомп'ютер XYZ-9000",
    },
}

NUMBER = 1000
REPEAT = 5


TEXT_ENCODING = "cp1251"


def load_text(path: Path) -> str:
    return path.read_text(encoding=TEXT_ENCODING)


def measure(func, text: str, pattern: str, number: int = NUMBER, repeat: int = REPEAT) -> float:
    """Повертає мінімальний середній час однієї операції у секундах."""
    timer = timeit.Timer(lambda: func(text, pattern))
    times = timer.repeat(repeat=repeat, number=number)
    return min(times) / number


def format_seconds(seconds: float) -> str:
    if seconds >= 1e-3:
        return f"{seconds * 1e3:.4f} мс"
    return f"{seconds * 1e6:.2f} мкс"


def main() -> None:
    texts = {name: load_text(path) for name, path in ARTICLE_FILES.items()}

    print("Перевірка коректності алгоритмів (індекс першого входження):\n")
    for text_name, text in texts.items():
        for pattern_kind, pattern in PATTERNS[text_name].items():
            naive_idx = text.find(pattern)
            print(f"  {text_name} | {pattern_kind:9s} ({pattern!r})  ожідається: {naive_idx}")
            for algo_name, func in ALGORITHMS.items():
                idx = func(text, pattern)
                mark = "OK" if idx == naive_idx else "FAIL"
                print(f"     {algo_name:22s}: {idx:6d}  [{mark}]")
        print()

    results: dict[tuple[str, str, str], float] = {}
    for text_name, text in texts.items():
        for pattern_kind, pattern in PATTERNS[text_name].items():
            for algo_name, func in ALGORITHMS.items():
                avg = measure(func, text, pattern)
                results[(text_name, pattern_kind, algo_name)] = avg

    print("=" * 78)
    print("Результати вимірювань (середній час одного пошуку)")
    print(f"timeit: number={NUMBER}, repeat={REPEAT}, береться min/number")
    print("=" * 78)

    header = f"{'Текст':<10} {'Підрядок':<12} {'Алгоритм':<24} {'Час':<14}"
    print(header)
    print("-" * len(header))
    for (text_name, pattern_kind, algo_name), avg in results.items():
        print(f"{text_name:<10} {pattern_kind:<12} {algo_name:<24} {format_seconds(avg):<14}")

    print()
    print("=" * 78)
    print("Найшвидший алгоритм у кожному сценарії")
    print("=" * 78)
    for text_name in ARTICLE_FILES:
        for pattern_kind in ("існуючий", "вигаданий"):
            subset = {
                algo: results[(text_name, pattern_kind, algo)] for algo in ALGORITHMS
            }
            winner = min(subset, key=subset.get)
            print(
                f"{text_name} | підрядок {pattern_kind:9s} -> {winner} "
                f"({format_seconds(subset[winner])})"
            )

    print()
    print("=" * 78)
    print("Сумарний час по кожному алгоритму на тексті")
    print("=" * 78)
    for text_name in ARTICLE_FILES:
        per_algo = {
            algo: sum(results[(text_name, kind, algo)] for kind in PATTERNS[text_name])
            for algo in ALGORITHMS
        }
        winner = min(per_algo, key=per_algo.get)
        for algo, total in per_algo.items():
            mark = " <-- найшвидший" if algo == winner else ""
            print(f"  {text_name} | {algo:<24}: {format_seconds(total)}{mark}")
        print()

    print("=" * 78)
    print("Загальний підсумок (сума часів по обох текстах і обох підрядках)")
    print("=" * 78)
    overall = {
        algo: sum(
            results[(text_name, kind, algo)]
            for text_name in ARTICLE_FILES
            for kind in PATTERNS[text_name]
        )
        for algo in ALGORITHMS
    }
    overall_winner = min(overall, key=overall.get)
    for algo, total in overall.items():
        mark = " <-- найшвидший загалом" if algo == overall_winner else ""
        print(f"  {algo:<24}: {format_seconds(total)}{mark}")

    mean_per_algo = {
        algo: statistics.mean(
            results[(text_name, kind, algo)]
            for text_name in ARTICLE_FILES
            for kind in PATTERNS[text_name]
        )
        for algo in ALGORITHMS
    }
    print()
    print("Середній час однієї операції по всіх сценаріях:")
    for algo, mean in mean_per_algo.items():
        print(f"  {algo:<24}: {format_seconds(mean)}")


if __name__ == "__main__":
    main()
