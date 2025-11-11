import random
import sys
import tkinter as tk
from tkinter import messagebox


CELL_SIZE = 20
GRID_WIDTH = 25
GRID_HEIGHT = 20
MOVE_INTERVAL_MS = 120

COLOR_BG = "#1e1e1e"
COLOR_GRID = "#2b2b2b"
COLOR_SNAKE = "#4caf50"
COLOR_SNAKE_HEAD = "#81c784"
COLOR_FOOD = "#ff5252"

KEY_DIRECTION = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
    "w": (0, -1),
    "s": (0, 1),
    "a": (-1, 0),
    "d": (1, 0),
}


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("经典贪吃蛇")
        self.root.resizable(False, False)

        self.score = 0
        self.best_score = 0
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.snake = []
        self.food = (0, 0)
        self.game_running = False
        self.timer_id = None

        self._build_ui()
        self._reset_game()

    def _build_ui(self) -> None:
        outer = tk.Frame(self.root, bg=COLOR_BG, padx=16, pady=16)
        outer.pack()

        header = tk.Frame(outer, bg=COLOR_BG)
        header.pack(fill="x")

        self.score_var = tk.StringVar(value="得分：0    最高：0")
        score_label = tk.Label(
            header,
            textvariable=self.score_var,
            fg="#fafafa",
            bg=COLOR_BG,
            font=("Microsoft YaHei", 12, "bold"),
        )
        score_label.pack(side="left")

        button_frame = tk.Frame(header, bg=COLOR_BG)
        button_frame.pack(side="right")

        restart_btn = tk.Button(
            button_frame,
            text="重新开始",
            command=self._reset_game,
            width=10,
            bg="#424242",
            fg="#fafafa",
            activebackground="#616161",
            relief="raised",
        )
        restart_btn.pack()

        canvas_width = GRID_WIDTH * CELL_SIZE
        canvas_height = GRID_HEIGHT * CELL_SIZE

        self.canvas = tk.Canvas(
            outer,
            width=canvas_width,
            height=canvas_height,
            bg=COLOR_BG,
            highlightthickness=0,
        )
        self.canvas.pack(pady=(12, 0))

        self._draw_grid()

        self.root.bind("<KeyPress>", self._on_key_press)

    def _draw_grid(self) -> None:
        for x in range(0, GRID_WIDTH * CELL_SIZE, CELL_SIZE):
            self.canvas.create_line(
                x,
                0,
                x,
                GRID_HEIGHT * CELL_SIZE,
                fill=COLOR_GRID,
            )
        for y in range(0, GRID_HEIGHT * CELL_SIZE, CELL_SIZE):
            self.canvas.create_line(
                0,
                y,
                GRID_WIDTH * CELL_SIZE,
                y,
                fill=COLOR_GRID,
            )

    def _reset_game(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.snake = [
            (start_x - 1, start_y),
            (start_x, start_y),
            (start_x + 1, start_y),
        ]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.game_running = True

        self._spawn_food()
        self._update_score()
        self._redraw()
        self._schedule_next_step()

    def _schedule_next_step(self) -> None:
        if self.game_running:
            self.timer_id = self.root.after(MOVE_INTERVAL_MS, self._game_step)

    def _update_score(self) -> None:
        if self.score > self.best_score:
            self.best_score = self.score
        self.score_var.set(f"得分：{self.score}    最高：{self.best_score}")

    def _spawn_food(self) -> None:
        available = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        if not available:
            self.food = None
            return
        self.food = random.choice(available)

    def _game_step(self) -> None:
        if not self.game_running:
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[-1]
        dx, dy = self.direction
        new_head = (
            (head_x + dx) % GRID_WIDTH,
            (head_y + dy) % GRID_HEIGHT,
        )

        if self._is_collision(new_head):
            self._handle_game_over()
            return

        self.snake.append(new_head)

        if self.food and new_head == self.food:
            self.score += 1
            self._update_score()
            self._spawn_food()
        else:
            self.snake.pop(0)

        self._redraw()
        self._schedule_next_step()

    def _is_collision(self, position: tuple[int, int]) -> bool:
        if len(self.snake) <= 1:
            return False
        return position in self.snake[1:]

    def _redraw(self) -> None:
        self.canvas.delete("game")

        for segment in self.snake[:-1]:
            self._draw_cell(segment, COLOR_SNAKE)
        if self.snake:
            self._draw_cell(self.snake[-1], COLOR_SNAKE_HEAD)

        if self.food:
            self._draw_cell(self.food, COLOR_FOOD)

    def _draw_cell(self, position: tuple[int, int], color: str) -> None:
        x, y = position
        x0 = x * CELL_SIZE
        y0 = y * CELL_SIZE
        x1 = x0 + CELL_SIZE
        y1 = y0 + CELL_SIZE
        self.canvas.create_rectangle(
            x0,
            y0,
            x1,
            y1,
            fill=color,
            outline=COLOR_BG,
            tags="game",
        )

    def _handle_game_over(self) -> None:
        self.game_running = False
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        self.canvas.create_text(
            GRID_WIDTH * CELL_SIZE // 2,
            GRID_HEIGHT * CELL_SIZE // 2,
            text="游戏结束",
            fill="#fafafa",
            font=("Microsoft YaHei", 24, "bold"),
            tags="game",
        )

        messagebox.showinfo("提示", "游戏结束，点击“重新开始”再试一次！")

    def _on_key_press(self, event: tk.Event) -> None:
        key = event.keysym
        if key not in KEY_DIRECTION:
            return

        proposed = KEY_DIRECTION[key]
        if not self._is_opposite_direction(proposed, self.direction):
            self.next_direction = proposed

    @staticmethod
    def _is_opposite_direction(a: tuple[int, int], b: tuple[int, int]) -> bool:
        return a[0] == -b[0] and a[1] == -b[1]


def main() -> None:
    root = tk.Tk()
    game = SnakeGame(root)
    root.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)

