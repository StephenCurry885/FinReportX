from __future__ import annotations
from typing import Any, Dict

try:
    import swanlab
except Exception:  # pragma: no cover
    swanlab = None  # type: ignore


class SwanLogger:
    def __init__(self, project: str = 'FinReportX', run_name: str | None = None, config: Dict[str, Any] | None = None):
        self.enabled = swanlab is not None
        if self.enabled:
            swanlab.init(project=project, experiment_name=run_name or 'run')
            if config:
                for k, v in config.items():
                    swanlab.config[k] = v

    def log(self, metrics: Dict[str, float], step: int | None = None):
        if self.enabled:
            swanlab.log(metrics, step=step)

    def finish(self):
        if self.enabled:
            swanlab.finish()
