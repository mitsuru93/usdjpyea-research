#!/usr/bin/env python3
"""Run simulator v1 candidate pipeline on OHLC CSV input."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from research.features import FEATURE_SET_VERSION, attach_features_to_candidates, build_feature_frame
from research.io.csv_loader import load_ohlc_csv
from research.scoring.summary import summarize_outcomes
from research.simulator.candidate_engine import ASSUMPTION_VERSION, build_candidates
from research.simulator.envelope import DEVIATION_RATE, EMA_SPAN, add_envelope_columns
from research.simulator.outcome_engine import DEFAULT_MAX_HOLDING_BARS, PIP_SIZE, evaluate_candidates
from research.simulator.session import INPUT_TIMEZONE_MODES, add_session_columns


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run pre-MT4 simulator v1 candidate engine.")
    parser.add_argument("--input-csv", required=True, help="Path to OHLC CSV input.")
    parser.add_argument("--output-dir", required=True, help="Directory for output CSV/YAML files.")
    parser.add_argument(
        "--input-timezone-mode",
        default="UTC",
        choices=sorted(INPUT_TIMEZONE_MODES),
        help="Input datetime timeline mode. UTC => derive JST by +9h; JST => raw datetime is JST.",
    )
    parser.add_argument(
        "--max-holding-bars",
        type=int,
        default=DEFAULT_MAX_HOLDING_BARS,
        help=f"Maximum holding bars for outcome evaluation (default: {DEFAULT_MAX_HOLDING_BARS}).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ohlc_df = load_ohlc_csv(args.input_csv)
    tagged_df = add_session_columns(ohlc_df, input_timezone_mode=args.input_timezone_mode)
    env_df = add_envelope_columns(tagged_df)
    feature_df = build_feature_frame(env_df)

    base_candidates = build_candidates(env_df)
    candidates_df = attach_features_to_candidates(base_candidates, feature_df)

    outcomes_df = evaluate_candidates(env_df, candidates_df, max_holding_bars=args.max_holding_bars)
    summaries = summarize_outcomes(outcomes_df)

    candidates_df.to_csv(output_dir / "candidates.csv", index=False)
    summaries["overall"].to_csv(output_dir / "summary_overall.csv", index=False)
    summaries["by_month"].to_csv(output_dir / "summary_by_month.csv", index=False)
    summaries["by_session"].to_csv(output_dir / "summary_by_session.csv", index=False)
    summaries["by_family"].to_csv(output_dir / "summary_by_family.csv", index=False)

    metadata = {
        "simulator_version": "v1",
        "feature_set_version": FEATURE_SET_VERSION,
        "assumption_version": ASSUMPTION_VERSION,
        "input_csv": str(Path(args.input_csv).resolve()),
        "symbol_timeframe_baseline": "USDJPY_M1",
        "pip_size": PIP_SIZE,
        "timeline_handling": {
            "raw_datetime_column": "datetime",
            "input_timezone_mode": args.input_timezone_mode,
            "jst_derivation": "UTC mode => raw +9h; JST mode => raw used directly",
            "session_and_month_source": "jst_datetime",
        },
        "envelope": {
            "ema_span": EMA_SPAN,
            "deviation_rate": DEVIATION_RATE,
        },
        "tp_sl_defaults": {
            "rev": {"tp_pips": 10, "sl_pips": 30},
            "trend": {"tp_pips": 10, "sl_pips": 20},
        },
        "same_bar_ambiguity_rule": "SL-first conservative",
        "entry_evaluation_rule": "Evaluate from next bar after signal bar",
        "entry_price_definition": "Signal reference price from touch-bar close, not broker fill price",
        "max_holding_bars": args.max_holding_bars,
        "notes": [
            "Candidate labeling engine only (not full MT4 backtester)",
            "No trend-environment gating implemented in v1",
            "No full position-lock/live execution semantics in v1",
            "MT4 remains final source of truth",
        ],
    }
    with (output_dir / "run_metadata.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(metadata, f, sort_keys=False)

    print(
        "Simulator v1 completed:",
        f"cand={len(candidates_df)}",
        f"wins={(outcomes_df['outcome_status'] == 'win').sum() if not outcomes_df.empty else 0}",
        f"losses={(outcomes_df['outcome_status'] == 'loss').sum() if not outcomes_df.empty else 0}",
        f"timeouts={(outcomes_df['outcome_status'] == 'timeout').sum() if not outcomes_df.empty else 0}",
        f"tz_mode={args.input_timezone_mode}",
        f"feature_set={FEATURE_SET_VERSION}",
        f"out={output_dir}",
    )


if __name__ == "__main__":
    main()
