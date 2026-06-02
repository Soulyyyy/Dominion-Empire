import math


class ActionWheel:
    """Roue d'action circulaire affichée au-dessus d'un canvas tkinter."""

    ANIMATION_DURATION_MS = 80
    ANIMATION_STEPS = 4
    OUTER_RADIUS = 90
    INNER_RADIUS = 32
    CANCEL_RADIUS = 30

    def __init__(self, canvas, x, y, actions, on_select, on_close=None):
        self.canvas = canvas
        self.cx = x
        self.cy = y
        self.actions = actions
        self.on_select = on_select
        self.on_close = on_close
        self._items = []
        self._label_items = []
        self._highlight_item = None
        self._cancel_item = None
        self._cancel_text = None
        self._current_index = None
        self._selected_index = None
        self._alive = True
        self._ignore_first_release = True
        self._events = []
        self._saved_bindings = {}
        self._build_animation()
        self._bind_events()

    def _build_animation(self):
        self._clear_items()
        for step in range(1, self.ANIMATION_STEPS + 1):
            scale = step / self.ANIMATION_STEPS
            self.canvas.after(int(step * self.ANIMATION_DURATION_MS / self.ANIMATION_STEPS),
                              lambda s=scale: self._build(s) if self._alive else None)

    def _build(self, scale=1.0):
        if not self._alive:
            return
        if self._items:
            self._clear_items()
        n = len(self.actions)
        if n == 0:
            return
        outer = max(1, int(self.OUTER_RADIUS * scale))
        inner = max(1, int(self.INNER_RADIUS * scale))
        cancel = max(1, int(self.CANCEL_RADIUS * scale))
        x0 = self.cx - outer
        y0 = self.cy - outer
        x1 = self.cx + outer
        y1 = self.cy + outer
        angle = 360 / max(1, n)
        start_angle = 90 - angle / 2

        bg_color = "#18202f"
        border_color = "#a08855"
        for index, action in enumerate(self.actions):
            if n == 1:
                extent = 360
                start = 0
            else:
                start = start_angle + index * angle
                extent = angle
            arc = self.canvas.create_arc(
                x0, y0, x1, y1,
                start=start, extent=extent,
                fill=bg_color,
                outline=border_color,
                width=max(2, int(2 * scale)),
                style="pieslice"
            )
            self._items.append(arc)
            label_angle = math.radians(start + extent / 2)
            label_radius = (inner + outer) // 2
            tx = self.cx + int(label_radius * math.cos(label_angle))
            ty = self.cy - int(label_radius * math.sin(label_angle))
            icon = action.get("icone", "")
            texte = action.get("texte", "")
            label_text = f"{icon} {texte}" if icon else texte
            label = self.canvas.create_text(
                tx, ty,
                text=label_text,
                fill="#f0e2b7",
                font=("Courier", max(8, int(10 * scale))),
                anchor="center"
            )
            self._label_items.append(label)

        self._cancel_item = self.canvas.create_oval(
            self.cx - cancel, self.cy - cancel,
            self.cx + cancel, self.cy + cancel,
            fill="#1b2736", outline="#ff6b6b", width=max(2, int(2 * scale))
        )
        self._cancel_text = self.canvas.create_text(
            self.cx, self.cy,
            text="✕",
            fill="#f0e2b7",
            font=("Courier", max(10, int(12 * scale)), "bold")
        )
        self._items.extend([self._cancel_item, self._cancel_text])

    def _bind_events(self):
        self.canvas.focus_set()
        self._events = [
            ("<Motion>", self._on_motion),
            ("<ButtonRelease-1>", self._on_button_release),
            ("<ButtonRelease-2>", self._on_button_release),
            ("<ButtonRelease-3>", self._on_button_release),
            ("<ButtonPress-1>", self._on_button_press),
            ("<KeyPress>", self._on_key),
        ]
        for event_name, handler in self._events:
            self._saved_bindings[event_name] = self.canvas.bind(event_name)
            self.canvas.bind(event_name, handler, add="+")

    def _unbind_events(self):
        for event_name, _ in self._events:
            previous_binding = self._saved_bindings.get(event_name)
            if previous_binding is None:
                self.canvas.unbind(event_name)
            else:
                self.canvas.bind(event_name, previous_binding)
        self._events.clear()
        self._saved_bindings.clear()

    def _clear_items(self):
        for item in self._items + self._label_items:
            try:
                self.canvas.delete(item)
            except Exception:
                pass
        self._items.clear()
        self._label_items.clear()
        if self._highlight_item is not None:
            try:
                self.canvas.delete(self._highlight_item)
            except Exception:
                pass
            self._highlight_item = None

    def _on_motion(self, evenement):
        if not self._items:
            return
        self._update_highlight(evenement.x, evenement.y)

    def _on_button_press(self, evenement):
        if not self._items:
            return
        selected = self._segment_from_point(evenement.x, evenement.y)
        if selected is None:
            if self._is_inside_cancel(evenement.x, evenement.y):
                self.close()
            return "break"
        return "break"

    def _on_button_release(self, evenement):
        if not self._items:
            return
        if self._ignore_first_release:
            self._ignore_first_release = False
            return "break"
        if self._is_inside_cancel(evenement.x, evenement.y):
            self.close()
            return "break"
        selected = self._segment_from_point(evenement.x, evenement.y)
        if selected is not None:
            self._trigger_action(selected)
        else:
            self.close()
        return "break"

    def _on_key(self, evenement):
        if evenement.keysym == "Escape":
            self.close()
            return
        if not self.actions:
            return
        if evenement.keysym in ("Left", "Down"):
            self._select_previous()
        elif evenement.keysym in ("Right", "Up"):
            self._select_next()
        elif evenement.keysym == "Return":
            if self._selected_index is not None:
                self._trigger_action(self._selected_index)
        self._render_selection()

    def _update_highlight(self, x, y):
        index = self._segment_from_point(x, y)
        if index == self._current_index:
            return
        self._current_index = index
        self._render_selection()

    def _segment_from_point(self, x, y):
        dx = x - self.cx
        dy = self.cy - y
        dist = math.hypot(dx, dy)
        if dist < self.CANCEL_RADIUS:
            return None
        if dist > self.OUTER_RADIUS:
            return None
        n = len(self.actions)
        if n == 1:
            return 0
        angle = math.degrees(math.atan2(dy, dx))
        if angle < 0:
            angle += 360
        segment_angle = 360 / n
        start_angle = 90 - segment_angle / 2
        raw = (angle - start_angle) % 360
        index = int(raw // segment_angle)
        return index if 0 <= index < n else None

    def _is_inside_cancel(self, x, y):
        return math.hypot(x - self.cx, y - self.cy) <= self.CANCEL_RADIUS

    def _render_selection(self):
        if self._highlight_item is not None:
            self.canvas.delete(self._highlight_item)
            self._highlight_item = None
        if self._current_index is None:
            self._selected_index = None
            return
        self._selected_index = self._current_index
        n = len(self.actions)
        outer = int(self.OUTER_RADIUS * 1.08)
        start = 90 - (360 / max(1, n)) / 2
        extent = 360 if n == 1 else 360 / n
        seg_start = start + self._selected_index * extent
        self._highlight_item = self.canvas.create_arc(
            self.cx - outer, self.cy - outer, self.cx + outer, self.cy + outer,
            start=seg_start, extent=extent,
            fill="#4d88ff",
            outline="",
            style="pieslice"
        )
        self.canvas.tag_lower(self._highlight_item)

    def _select_previous(self):
        if self._selected_index is None:
            self._selected_index = 0
        else:
            self._selected_index = (self._selected_index - 1) % len(self.actions)
        self._current_index = self._selected_index

    def _select_next(self):
        if self._selected_index is None:
            self._selected_index = 0
        else:
            self._selected_index = (self._selected_index + 1) % len(self.actions)
        self._current_index = self._selected_index

    def _trigger_action(self, index):
        action = self.actions[index]
        self.close()
        if self.on_select:
            self.on_select(action, index)

    def close(self):
        self._alive = False
        self._unbind_events()
        self._clear_items()
        if self.on_close:
            self.on_close()
