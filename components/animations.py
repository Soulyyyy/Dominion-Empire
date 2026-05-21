class FadeIn:
    """Anime un fondu en entrée en appelant `apply_fn(alpha)` avec alpha de 0 à 255."""
    def __init__(self, canvas, apply_fn, step=5, interval_ms=30, delay_ms=1000):
        self.canvas = canvas
        self.apply_fn = apply_fn
        self.step = step
        self.interval_ms = interval_ms
        self.alpha = 0
        canvas.after(delay_ms, self._tick)

    def _tick(self):
        if self.alpha < 255:
            self.alpha = min(255, self.alpha + self.step)
            self.apply_fn(self.alpha)
            self.canvas.after(self.interval_ms, self._tick)
