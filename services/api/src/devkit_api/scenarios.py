from pathlib import Path

import yaml

from devkit_api.models import ScenarioSummary


def load_scenarios(scenarios_dir: Path) -> dict[str, ScenarioSummary]:
    """Load safe public scenario metadata; never expose reference_solution_ref."""
    catalog: dict[str, ScenarioSummary] = {}
    if not scenarios_dir.is_dir():
        return catalog

    for manifest_path in sorted(scenarios_dir.glob("*/scenario.yaml")):
        raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or "id" not in raw:
            continue
        summary = ScenarioSummary(
            id=raw["id"],
            version=str(raw.get("version", "1.0.0")),
            mode=raw["mode"],
            title=raw.get("title", {}),
            languages=raw.get("languages", ["tr", "en"]),
            code_languages=raw.get("code_languages", []),
            level=raw.get("level", "senior"),
            duration_minutes=int(raw.get("duration_minutes", 45)),
            summary=raw.get("summary", {}),
        )
        catalog[summary.id] = summary
    return catalog
