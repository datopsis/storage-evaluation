"""Compare trigger-window and serial-repair Markov loss approximations.

Model, derivation and hand cases: docs/research/DURABILITY-DR.md (2026-12-25).
Only independent, disjoint, fully protected MDS groups are represented.
The correlated factor is a sensitivity multiplier, not a common-cause model.
"""

from __future__ import annotations

import argparse
import json
import math


NOTICE = (
    "Illustrative proxy/serial-repair Markov approximations, not measured durability or a bound. "
    "Markov assumes total repair rate mu, not i*mu, and rare failures versus repair. "
    "Planning uses the larger annual loss estimate. "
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


def _annual_probability(log_intensity: float | None) -> tuple[float, float | None]:
    """Map an annual intensity to probability/nines without losing rare tails."""
    if log_intensity is None:
        return 0.0, None
    if log_intensity >= math.log(746):
        return 1.0, 0.0
    intensity = math.exp(log_intensity)
    probability = -math.expm1(-intensity)
    nines = -math.log10(probability) if probability else -log_intensity / math.log(10)
    return probability, nines


def calculate(
    k: int,
    m: int,
    afr: float,
    repair_hours: float,
    disks: int,
    nodes: int | None = None,
    correlated_factor: float = 1.0,
) -> dict:
    """Return both annual payload-loss estimates and their pessimistic planning value.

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
    log_intensity = markov_log_intensity = None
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
        base = math.log(groups) + math.log(width) + math.log(afr) + math.log(correlated_factor)
        log_intensity = base + log_tail
        # Serial repair: A=n*(n-1)*...*(n-m), rate=A*lambda^(m+1)*tau^m.
        # Aggarwal et al., arXiv:1311.4096v2, section IV, equation (6).
        # Parallel repair at i*mu has a different leading coefficient.
        markov_log_intensity = base
        if m:
            markov_log_intensity += (
                math.fsum(math.log(width - i) for i in range(1, m + 1))
                + m * math.log(afr) + m * math.log(repair_hours / 8760)
            )
    probability, nines = _annual_probability(log_intensity)
    markov_probability, markov_nines = _annual_probability(markov_log_intensity)
    # Compare log intensities, so underflow or saturation cannot hide the larger model.
    use_markov = zero_hazard or markov_log_intensity >= log_intensity
    planning_probability = markov_probability if use_markov else probability
    planning_nines = markov_nines if use_markov else nines
    return {
        "model": "trigger-window-and-serial-repair-markov-v2",
        "k": k, "m": m, "disks": disks, "nodes": nodes, "groups": groups,
        "afr_event_rate_per_year": afr, "repair_hours": repair_hours,
        "correlated_sensitivity_factor": correlated_factor,
        "annual_loss_probability_proxy": probability,
        "model_nines": nines,  # Legacy field: proxy nines only; use planning_model_nines.
        "annual_loss_probability_markov_approx": markov_probability,
        "markov_model_nines": markov_nines,
        "markov_probability_underflow": not zero_hazard and markov_probability == 0,
        "log_annual_markov_intensity": markov_log_intensity,
        "annual_loss_probability_planning": planning_probability,
        "planning_model_nines": planning_nines,
        "planning_model": "serial-repair-markov-approximation" if use_markov else "trigger-window-proxy",
        "planning_probability_underflow": not zero_hazard and planning_probability == 0,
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
