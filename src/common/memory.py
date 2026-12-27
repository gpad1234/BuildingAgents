"""Save agent conversations in a local database file, so they survive a restart."""
import sqlite3
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

MEMORY_FILE = Path(__file__).resolve().parents[2] / "agent_memory.db"


class FileMemory(SqliteSaver):
    def put(self, config, checkpoint, metadata, new_versions):
        # LangGraph 0.4 adds a copy of the new messages here that SqliteSaver can't store.
        # The messages themselves are saved in the checkpoint, so nothing is lost.
        metadata = {key: value for key, value in metadata.items() if key != "writes"}
        return super().put(config, checkpoint, metadata, new_versions)


def open_memory(path=MEMORY_FILE) -> FileMemory:
    return FileMemory(sqlite3.connect(path, check_same_thread=False))
