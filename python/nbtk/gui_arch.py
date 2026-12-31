"""Desktop GUI architecture contract; no GUI dependency is added."""
from dataclasses import dataclass


@dataclass(frozen=True)
class GuiContract:
    name: str
    purpose: str
    backend: str = "nbtk.cli"


GUI_CONTRACTS = (
    GuiContract("project-picker", "Select project and output directories"),
    GuiContract("analysis-runner", "Run advanced analysis without changing project files"),
    GuiContract("report-viewer", "Render JSON/CSV/HTML reports"),
    GuiContract("profile-selector", "Select LOW/MEDIUM/HIGH/ULTRA/AAA"),
    GuiContract("benchmark-view", "Display real local benchmark samples"),
)


def gui_architecture():
    return {"schema": "northbound-gui-contract-v1",
            "dependency_policy": "no GUI dependency added; future desktop shell uses backend",
            "contracts": [{"name": c.name, "purpose": c.purpose, "backend": c.backend}
                          for c in GUI_CONTRACTS]}
