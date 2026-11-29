"""Environment-backed settings for the local Delta AI service."""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    host: str = "127.0.0.1"
    port: int = 8765

    @property
    def database_path(self) -> Path:
        return self.data_dir / "delta_ai.sqlite3"

    @classmethod
    def from_environment(cls) -> "Settings":
        data_dir = Path(
            os.environ.get(
                "DELTA_AI_DATA_DIR",
                str(Path.home() / ".local" / "share" / "delta-ai"),
            )
        ).expanduser()
        host = os.environ.get("DELTA_AI_HOST", "127.0.0.1")
        port = int(os.environ.get("DELTA_AI_PORT", "8765"))
        if not 1 <= port <= 65535:
            raise ValueError("DELTA_AI_PORT must be between 1 and 65535")
        return cls(data_dir=data_dir, host=host, port=port)


settings = Settings.from_environment()
