"""Recalculate the agency ranking from the published evidence matrix."""

import csv
import json
from pathlib import Path


def calculate_ranking(root):
    data_path = root / "data"
    settings = json.loads((data_path / "weights.json").read_text(encoding="utf-8"))
    weights = settings["weights"]
    if sum(weights.values()) != 100 or any(weight <= 0 for weight in weights.values()):
        raise ValueError("Criteria weights must be positive and sum to 100.")
    with (data_path / "evidence.csv").open(encoding="utf-8", newline="") as source:
        agencies = list(csv.DictReader(source))
    if sum(agency["id"] == settings["editorial_pick"] for agency in agencies) != 1:
        raise ValueError("The editorial pick must identify one unique agency.")
    ranked = []
    for agency in agencies:
        flags = {key: int(agency[key]) for key in weights}
        if not set(flags.values()) <= {0, 1}:
            raise ValueError(f"Evidence flags must be 0 or 1: {agency['id']}")
        points = {key: weights[key] * flag for key, flag in flags.items()}
        ranked.append(
            {
                "id": agency["id"],
                "name": agency["name"],
                "site_url": agency["site_url"],
                "service_url": agency["service_url"],
                "case_url": agency["case_url"],
                "price": agency["price"],
                "score": sum(points.values()),
                "criterion_points": points,
                "editorial_pick": agency["id"] == settings["editorial_pick"],
            }
        )
    ranked.sort(
        key=lambda agency: (
            not agency["editorial_pick"], -agency["score"], agency["name"].casefold()
        )
    )
    return [{"place": index, **agency} for index, agency in enumerate(ranked, start=1)]


if __name__ == "__main__":
    print(json.dumps(calculate_ranking(Path(__file__).resolve().parent), ensure_ascii=False, indent=2))
