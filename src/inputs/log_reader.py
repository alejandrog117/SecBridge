from pathlib import Path
import os


class LogReader:
    """Monitor a log file and handle rotation and truncation."""

    def __init__(self, path):
        self.path = Path(path)
        self.file = None
        self.identity = None
        self.initialized = False

    def _open(self, start_at_end=False):
        """Open the current log file."""

        try:
            self.file = open(self.path, "rb")
        except FileNotFoundError:
            return False

        stat = os.fstat(self.file.fileno())
        self.identity = (stat.st_dev, stat.st_ino)

        if start_at_end:
            self.file.seek(0, os.SEEK_END)

        self.initialized = True


        return True

    def read_line(self):
        """Read one complete line without blocking."""

        if self.file is None:
            if not self._open(
                start_at_end=not self.initialized
            ):
                return None

        try:
            stat = self.path.stat()
        except FileNotFoundError:
            stat = None

        if stat is not None:
            current_identity = (stat.st_dev, stat.st_ino)

            # Detect file truncation
            if current_identity == self.identity:
                if stat.st_size < self.file.tell():
                    self.file.seek(0)

                    print(
                        f"SecBridge: Log truncated: {self.path}"
                    )

        position = self.file.tell()
        line = self.file.readline()

        # Return complete lines
        if line.endswith(b"\n"):
            return line.decode("utf-8", errors="replace")

        # Preserve incomplete lines
        self.file.seek(position)

        # Detect log rotation after draining the old file
        if stat is not None:
            current_identity = (stat.st_dev, stat.st_ino)

            if current_identity != self.identity:
                print(
                    f"SecBridge: Log rotated: {self.path}"
                )

                self.close()
                self._open(start_at_end=False)

        return None

    def close(self):
        """Close the monitored log file."""

        if self.file is not None:
            self.file.close()
            self.file = None
