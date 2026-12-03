"""Engagement checkpoint'lari: faz bitince damgala, kaldigin yerden devam et.
Agent gucunu SALDIRI yonunde degil SAHA GUVENILIRLIGI yonunde artirir:
engagement yarida kesilirse ( elektrik, ollama cokmesi ) islem tekrarlanmaz.
"""
import json, os, time

PHASES = ["recon", "specialists", "exploit", "post", "report"]


class Checkpoint:
    def __init__(self, base=None):
        base = base or os.environ.get("KARAFSA_STATE", "/var/lib/karafsa")
        self.dir = os.path.join(base, "checkpoints")
        os.makedirs(self.dir, exist_ok=True)

    def path(self, phase):
        return os.path.join(self.dir, "%s.done" % phase)

    def mark(self, phase, meta=None):
        with open(self.path(phase), "w") as f:
            json.dump({"phase": phase, "ts": time.time(),
                       "meta": meta or {}}, f)

    def done(self, phase):
        try:
            with open(self.path(phase)) as f:
                json.load(f)
            return True
        except (OSError, ValueError):
            return False

    def age(self, phase):
        """Fazin isaretlenmesinden bu yana gecen saniye; isaretlenmemisse None."""
        try:
            with open(self.path(phase)) as f:
                data = json.load(f)
            return time.time() - data.get("ts", time.time())
        except (OSError, ValueError):
            return None

    def done_list(self):
        return [p for p in PHASES if self.done(p)]

    def pending(self):
        done = set(self.done_list())
        return [p for p in PHASES if p not in done]

    def clear(self):
        for p in PHASES:
            try:
                os.remove(self.path(p))
            except OSError:
                pass
