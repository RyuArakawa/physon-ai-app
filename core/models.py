from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass
class Generation:
    id: int
    feature: str
    title: str
    input_summary: dict
    output: str
    model: str
    is_favorite: bool
    created_at: str

    @classmethod
    def from_row(cls, row) -> "Generation":
        return cls(
            id=row["id"],
            feature=row["feature"],
            title=row["title"],
            input_summary=json.loads(row["input_summary"]),
            output=row["output"],
            model=row["model"],
            is_favorite=bool(row["is_favorite"]),
            created_at=row["created_at"],
        )
