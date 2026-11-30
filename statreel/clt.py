"""Deterministic data for the Central Limit Theorem explainer."""

from dataclasses import dataclass

import numpy as np

SAMPLE_SIZES = (1, 2, 5, 30)
X_MAX = 3.0
BIN_COUNT = 60
CHUNK_SIZE = 8_192


@dataclass(frozen=True)
class CLTData:
    edges: np.ndarray
    densities: dict[int, np.ndarray]
    normal_density: np.ndarray
    repeats: int


def simulate_clt(seed: int = 2026, repeats: int = 40_000) -> CLTData:
    """Simulate exponential sample means using bounded temporary memory."""
    if repeats < 1:
        raise ValueError("repeats must be a positive integer")

    rng = np.random.default_rng(seed)
    edges = np.linspace(0.0, X_MAX, BIN_COUNT + 1)
    bin_width = edges[1] - edges[0]
    densities: dict[int, np.ndarray] = {}

    for sample_size in SAMPLE_SIZES:
        counts = np.zeros(BIN_COUNT, dtype=np.int64)
        remaining = repeats
        while remaining:
            batch_size = min(CHUNK_SIZE, remaining)
            sample_means = rng.exponential(
                scale=1.0, size=(batch_size, sample_size)
            ).mean(axis=1)
            counts += np.histogram(sample_means, bins=edges)[0]
            remaining -= batch_size
        densities[sample_size] = counts / (repeats * bin_width)

    centers = (edges[:-1] + edges[1:]) / 2
    standard_error = 1 / np.sqrt(SAMPLE_SIZES[-1])
    normal_density = np.exp(-0.5 * ((centers - 1) / standard_error) ** 2)
    normal_density /= standard_error * np.sqrt(2 * np.pi)

    return CLTData(
        edges=edges,
        densities=densities,
        normal_density=normal_density,
        repeats=repeats,
    )
