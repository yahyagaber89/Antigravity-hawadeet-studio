"""File System Watcher Utility for Hawadeet Business Studio.

Monitors media/raw_footage/ for raw camera video drops (State 4 -> State 5),
and media/filmora_exports/ for finalized video renders (State 5 -> State 6).
"""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Callable, Optional, Set

try:
    from watchdog.events import FileSystemEventHandler
    from watchdog.observers import Observer
except ImportError:
    from tools.asset_engine import FileSystemEventHandler, Observer

logger = logging.getLogger("studio.orchestrator.watcher")


class MediaFolderEventHandler(FileSystemEventHandler):
    """Event handler detecting complete, stabilized media file writes."""

    def __init__(
        self,
        callback: Callable[[Path], None],
        allowed_extensions: Optional[Set[str]] = None,
        stabilization_seconds: float = 2.0,
    ):
        super().__init__()
        self.callback = callback
        self.allowed_extensions = allowed_extensions or {".mp4", ".mov", ".mkv", ".wav"}
        self.stabilization_seconds = stabilization_seconds
        self._processed: Set[str] = set()

    def on_created(self, event) -> None:
        if event.is_directory:
            return
        file_path = Path(event.src_path)
        if file_path.suffix.lower() not in self.allowed_extensions:
            return

        str_path = str(file_path.resolve())
        if str_path in self._processed:
            return

        logger.info(f"Detected incoming media file: {file_path}")
        # Wait for file write/transfer stabilization
        time.sleep(self.stabilization_seconds)

        self._processed.add(str_path)
        try:
            self.callback(file_path)
        except Exception as e:
            logger.error(f"Error executing callback for {file_path}: {e}", exc_info=True)


class StudioFolderWatcher:
    """Manages directory observation for automated pipeline handoffs."""

    def __init__(
        self,
        watch_dir: Path,
        callback: Callable[[Path], None],
        allowed_extensions: Optional[Set[str]] = None,
    ):
        self.watch_dir = Path(watch_dir)
        self.watch_dir.mkdir(parents=True, exist_ok=True)
        self.callback = callback
        self.allowed_extensions = allowed_extensions
        self.observer = Observer()
        self.handler = MediaFolderEventHandler(callback, allowed_extensions)

    def start(self, blocking: bool = False) -> None:
        """Start directory observer."""
        self.observer.schedule(self.handler, str(self.watch_dir), recursive=False)
        self.observer.start()
        logger.info(f"Studio watcher started on {self.watch_dir}")

        if blocking:
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                self.stop()

    def stop(self) -> None:
        """Stop directory observer."""
        self.observer.stop()
        self.observer.join()
        logger.info(f"Studio watcher stopped on {self.watch_dir}")


def trigger_state_4_on_footage(
    video_path: Path,
    orchestrator: Optional[object] = None,
) -> dict:
    """Trigger Hawadeet OS v5 STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY when shoot footage drops."""
    from studio.orchestrator.pipeline import StudioPipelineOrchestrator

    orch = orchestrator if isinstance(orchestrator, StudioPipelineOrchestrator) else StudioPipelineOrchestrator()
    logger.info("Triggering STATE_4 post-production & creative agency for: %s", video_path)
    return orch.run_state_4_post_and_creative_agency(video_path=Path(video_path))


def create_raw_footage_watcher(
    watch_dir: Optional[Path] = None,
    orchestrator: Optional[object] = None,
) -> StudioFolderWatcher:
    """Create a StudioFolderWatcher bound to media/raw_footage/ -> STATE_4."""
    target_dir = Path(watch_dir) if watch_dir else (Path(__file__).resolve().parent.parent.parent / "media" / "raw_footage")
    return StudioFolderWatcher(
        watch_dir=target_dir,
        callback=lambda fp: trigger_state_4_on_footage(fp, orchestrator=orchestrator),
    )
