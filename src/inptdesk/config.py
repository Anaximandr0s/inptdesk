"""Settings read from the environment."""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    data_dir: Path
    export_dir: Path


def load_config() -> Config:
    return Config(
        data_dir=Path(os.environ.get("INPT_DATA_DIR", ".inptdesk")),
        export_dir=Path(os.environ.get("INPT_EXPORT_DIR", "exports")),
    )
