"""Illustrative trigger-window proxy, not a service durability prediction.

Model, derivation and hand cases: docs/research/DURABILITY-DR.md (2026-12-25).
Only independent, disjoint, fully protected MDS groups are represented.
The correlated factor is a sensitivity multiplier, not a common-cause model.
"""

from __future__ import annotations

import argparse
import json
import math


NOTICE = (
    "Illustrative trigger-window/Poisson proxy, not measured durability or a bound. "
    "Assumes disjoint fully protected groups and independent fragment failures. "
    "Node count checks feasibility only; factor is sensitivity, not correlation. "
    "Excludes metadata, latent faults, real placement, software errors and backup."
)


def _integer(name: str, value: int, minimum: int) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def _real(name: str, value: float, minimum: float, maximum: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    if not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be finite in [{minimum}, {maximum}]")


def calculate(
    k: int,
    m: int,
    afr: float,
    repair_hours: float,
    disks: int,
    nodes: int | None = None,
    correlated_factor: float = 1.0,
) -> dict:
    """Return annual payload-loss proxy and model nines; AFR is an event rate.

    Replication r is represented as k=1, m=r-1. A 365-day year is used.
    Disks must form complete disjoint sets, one fragment per node per set.
    Width <=64 and finite parameter bounds keep this a small planning tool.
    No native runtime, network, cloud or candidate interaction is performed.
    """
    _integer("k", k, 1)
    _integer("m", m, 0)
    width = k + m
    if width > 64:
        raise ValueError("k+m must be <= 64")
    _integer("disks", disks, width)
    if disks % width:
        raise ValueError("disks must be divisible by k+m (disjoint full sets)")
    if disks > 10**12:
        raise ValueError("disks must be <= 10^12")
    nodes = disks if nodes is None else nodes
    _integer("nodes", nodes, width)
    if nodes > disks:
        raise ValueError("nodes cannot exceed disks")
    _real("afr", afr, 0, 1)
    _real("repair_hours", repair_hours, 0, 8760)
    _real("correlated_factor", correlated_factor, 1, 10**12)
    # Positive lower bounds avoid underflow before logarithms are taken.
    if 0 < afr < 1e-12 or 0 < repair_hours < 1e-6:
        raise ValueError("positive afr >= 1e-12 and repair_hours >= 1e-6 required")
    groups = disks // width
    zero_hazard = afr == 0 or (m > 0 and repair_hours == 0)
    log_intensity = None
    if not zero_hazard:
        log_tail = 0.0
        if m:
            h = afr * (repair_hours / 8760)
            log_q = math.log(-math.expm1(-h))
            # log(1-q) is exactly -h in the exponential model.
            terms = [
                math.log(math.comb(width - 1, j))
                + j * log_q - (width - 1 - j) * h
                for j in range(m, width)
            ]
            peak = max(terms)
            log_tail = peak + math.log(math.fsum(math.exp(t - peak) for t in terms))
        log_intensity = (
            math.log(groups) + math.log(width) + math.log(afr)
            + log_tail + math.log(correlated_factor)
        )
    if log_intensity is None:
        probability, nines = 0.0, None
    elif log_intensity >= math.log(746):
        probability, nines = 1.0, 0.0
    else:
        intensity = math.exp(log_intensity)
        probability = -math.expm1(-intensity)
        # Preserve finite model nines even if probability underflows to zero.
        nines = -math.log10(probability) if probability else -log_intensity / math.log(10)
    return {
        "model": "trigger-window-poisson-proxy-v1",
        "k": k, "m": m, "disks": disks, "nodes": nodes, "groups": groups,
        "afr_event_rate_per_year": afr, "repair_hours": repair_hours,
        "correlated_sensitivity_factor": correlated_factor,
        "annual_loss_probability_proxy": probability,
        "model_nines": nines,
        "zero_modeled_hazard": zero_hazard,
        "probability_underflow": not zero_hazard and probability == 0,
        "log_annual_trigger_intensity": log_intensity,
        "notice": NOTICE,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--replicas", type=int, help="r replicas, equivalent to k=1,m=r-1")
    modes.add_argument("--ec", nargs=2, type=int, metavar=("K", "M"))
    parser.add_argument("--afr", type=float, default=.02, help="annualized event rate, .02=2%%")
    parser.add_argument("--repair-hours", type=float, default=24)
    parser.add_argument("--disks", type=int, required=True)
    parser.add_argument("--nodes", type=int, help="defaults to one node per disk")
    parser.add_argument("--correlated-factor", type=float, default=1,
                        help="sensitivity multiplier >=1; NOT a correlation model")
    args = parser.parse_args(argv)
    k, m = (1, args.replicas - 1) if args.replicas is not None else args.ec
    try:
        result = calculate(k, m, args.afr, args.repair_hours, args.disks,
                           args.nodes, args.correlated_factor)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
