from queue import Queue, Empty, Full
from threading import Thread, Event

from inputs.suricata import read_suricata
from inputs.zeek import read_zeek


# Registry of supported input readers
INPUT_READERS = {
    "suricata": read_suricata,
    "zeek": read_zeek
}


class InputManager:
    """Manage multiple SecBridge input readers."""

    def __init__(self, config):
        self.config = config
        self.queue = Queue(maxsize=1000)
        self.stop_event = Event()
        self.workers = []

    def _worker(self, source, reader, path):
        """Read events from an individual input."""

        events = reader(path, self.stop_event)

        try:
            for event in events:

                while not self.stop_event.is_set():
                    try:
                        self.queue.put(
                            (source, event),
                            timeout=0.5
                        )
                        break

                    except Full:
                        continue

                if self.stop_event.is_set():
                    break

        except Exception as error:
            print(f"SecBridge: {source} input error: {error}")

        finally:
            events.close()

    def start(self):
        """Start all enabled and supported inputs."""

        for source, settings in self.config.items():

            if not settings.get("enabled", False):
                continue

            reader = INPUT_READERS.get(source)

            if reader is None:
                print(
                    f"SecBridge: Unsupported input: {source}"
                )
                continue

            worker = Thread(
                target=self._worker,
                args=(source, reader, settings["path"]),
                name=f"secbridge-{source}",
                daemon=True
            )

            self.workers.append(worker)
            worker.start()

            print(f"SecBridge: Monitoring {source.capitalize()}")

        return len(self.workers)

    def read_events(self):
        """Retrieve events from the shared queue."""

        while not self.stop_event.is_set():

            try:
                yield self.queue.get(timeout=0.5)

            except Empty:
                if not any(
                    worker.is_alive()
                    for worker in self.workers
                ):
                    break

    def stop(self):
        """Signal all input workers to stop."""

        self.stop_event.set()

        for worker in self.workers:
            worker.join(timeout=2)

        print("SecBridge: Stopped.")
