import math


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


class Sway:
    """Oscillation horizontale douce en appelant `apply_fn(dx)` avec un sinus."""
    def __init__(self, canvas, apply_fn, amplitude=6, speed=0.03, interval_ms=30, phase=0.0):
        self.canvas = canvas
        self.apply_fn = apply_fn
        self.amplitude = amplitude
        self.speed = speed
        self.interval_ms = interval_ms
        self.step = phase
        self._tick()

    def _tick(self):
        self.apply_fn(self.amplitude * math.sin(self.step))
        self.step += self.speed
        self.canvas.after(self.interval_ms, self._tick)
