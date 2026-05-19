import math


class PrecisionSmooth:
    def __init__(self, screen_w: int, screen_h: int, alpha_base: float = 0.15, noise_gate: int = 3):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.alpha_base = alpha_base
        self.noise_gate = noise_gate
        self.curr_x = 0.0
        self.curr_y = 0.0
        self.initialized = False

    def reset(self):
        self.initialized = False

    def smooth(self, tx: float, ty: float) -> tuple[int, int]:
        if not self.initialized:
            self.curr_x, self.curr_y = tx, ty
            self.initialized = True
        dist = math.hypot(tx - self.curr_x, ty - self.curr_y)
        if dist < self.noise_gate:
            return int(self.curr_x), int(self.curr_y)
        alpha = min(self.alpha_base + (dist / self.screen_w) * 0.4, 0.8)
        self.curr_x = alpha * tx + (1 - alpha) * self.curr_x
        self.curr_y = alpha * ty + (1 - alpha) * self.curr_y
        return int(self.curr_x), int(self.curr_y)
