
import json
import os


class JsonStore:

    def __init__(self, filename):
        self.filename = filename

        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as file:
                    self.data = json.load(file)

            except (json.JSONDecodeError, OSError):
                self.data = {
                    "rooms": [],
                    "bookings": []
                }
        else:
            self.data = {
                "rooms": [],
                "bookings": []
            }

        self.data.setdefault("rooms", [])
        self.data.setdefault("bookings", [])

        self.commit()

    def commit(self):
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(
                self.data,
                file,
                indent=4,
                ensure_ascii=False
            )

    def close(self):
        self.commit()
