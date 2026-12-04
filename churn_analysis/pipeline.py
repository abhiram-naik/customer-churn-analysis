"""End-to-end pipeline: download -> clean -> validate -> model -> load -> SQL -> charts -> findings.

Usage:
    python -m churn_analysis.pipeline                   # full run (downloads the source once)
    python -m churn_analysis.pipeline --from-processed  # skip download, use data/processed/customers.csv
"""
from __future__ import annotations

import argparse
import sys

from . import charts, config, extract, load, model, queries, report, transform


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from-processed", action="store_true",
                        help="read data/processed/customers.csv instead of downloading the source file")
    args = parser.parse_args(argv)

    if args.from_processed:
        print("1/6 Reading data/processed/customers.csv")
        customers = load.read_customers()
    else:
        print("1/6 Downloading (checksum-verified) and cleaning the source CSV")
        extract.download()
        customers = transform.clean(extract.read_raw())

    print("2/6 Validating")
    problems = transform.validate(customers)
    if problems:
        for p in problems:
            print(f"  FAIL: {p}")
        return 1
    print(f"  all checks passed ({len(customers):,} customers)")

    print("3/6 Training and evaluating the churn model")
    model_tables = model.evaluate(customers)
    scores = model.score_customers(customers)
    auc = model_tables["model_metrics"].set_index("metric").loc["test_roc_auc", "value"]
    print(f"  test ROC AUC {auc:.3f}")

    print("4/6 Writing processed CSVs and the DuckDB warehouse")
    tables = {"customers": customers, "customer_scores": scores}
    load.write_csvs(tables)
    con = load.build_warehouse(tables)

    print("5/6 Running SQL analysis")
    results = queries.run_all(con)
    config.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    for name, df in model_tables.items():
        df.to_csv(config.TABLES_DIR / f"{name}.csv", index=False)
        results[name] = df
    print(f"  {len(results)} tables -> {config.TABLES_DIR.relative_to(config.ROOT)}/")

    print("6/6 Charts and findings")
    paths = charts.make_all(results)
    report.write(results)
    print(f"  {len(paths)} charts -> {config.FIGURES_DIR.relative_to(config.ROOT)}/, reports/FINDINGS.md")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
