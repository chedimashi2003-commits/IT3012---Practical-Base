import random
import tkinter as tk
from agent import SearchAgent


class VisualGridHuntGame:
    def __init__(self, width=10, height=10, num_food=10, num_opponents=2, custom_walls=None):
        self.width = width
        self.height = height
        self.agent_pos = [0, 0]
        self.agent_direction = "Up"

        self.walls = set(custom_walls) if custom_walls is not None else {
            (2, 2), (2, 3), (5, 5), (6, 5), (3, 7)
        }

        self.food_positions = set()
        while len(self.food_positions) < num_food:
            pos = (random.randint(0, self.width - 1),
                   random.randint(0, self.height - 1))
            if pos != (0, 0) and pos not in self.walls:
                self.food_positions.add(pos)

        self.toxic_traps = set()
        while len(self.toxic_traps) < 3:
            pos = (random.randint(0, self.width - 1),
                   random.randint(0, self.height - 1))
            if (pos != (0, 0) and pos not in self.walls
                    and pos not in self.food_positions):
                self.toxic_traps.add(pos)

        self.opponents = []
        while len(self.opponents) < num_opponents:
            pos = [random.randint(0, self.width - 1),
                   random.randint(0, self.height - 1)]
            t = tuple(pos)
            if (t != (0, 0) and t not in self.walls
                    and t not in self.food_positions
                    and t not in self.toxic_traps):
                self.opponents.append(pos)

        self.score = 0
        self.steps = 0
        self.collision = False

    def get_ahead_position(self):
        x, y = self.agent_pos
        directions = {
            "Up": (x, y + 1),
            "Down": (x, y - 1),
            "Left": (x - 1, y),
            "Right": (x + 1, y)
        }
        return directions.get(self.agent_direction, (x, y))

    def get_percept(self):
        ahead = self.get_ahead_position()
        outside = not (0 <= ahead[0] < self.width and 0 <= ahead[1] < self.height)

        return {
            "wall_ahead": outside or ahead in self.walls,
            "food_here": tuple(self.agent_pos) in self.food_positions,
            "smells_toxin": tuple(self.agent_pos) in self.toxic_traps,
            "agent_pos": tuple(self.agent_pos),
            "grid_size": (self.width, self.height),
            "walls": list(self.walls),
            "all_food": list(self.food_positions),
            "tile_facts": {
                trap: [
                    "TargetVisible",
                    "HasDust",
                    "BloodseekerMissing"
                ]
                for trap in self.toxic_traps
            }
        }

    def turn_left(self):
        directions = ["Up", "Left", "Down", "Right"]
        i = directions.index(self.agent_direction)
        self.agent_direction = directions[(i + 1) % 4]

    def turn_right(self):
        directions = ["Up", "Right", "Down", "Left"]
        i = directions.index(self.agent_direction)
        self.agent_direction = directions[(i + 1) % 4]

    def execute_action(self, action):
        self.steps += 1
        old_pos = list(self.agent_pos)

        if action == "TurnLeft":
            self.turn_left()

        elif action == "TurnRight":
            self.turn_right()

        elif action in ["Up", "Down", "Left", "Right"]:
            self.agent_direction = action
            nx, ny = self.get_ahead_position()

            if (nx < 0 or nx >= self.width or
                    ny < 0 or ny >= self.height or
                    (nx, ny) in self.walls):
                self.score -= 5
            else:
                self.agent_pos = [nx, ny]

        elif action == "MoveForward":
            nx, ny = self.get_ahead_position()

            if (nx < 0 or nx >= self.width or
                    ny < 0 or ny >= self.height or
                    (nx, ny) in self.walls):
                self.score -= 5
            else:
                self.agent_pos = [nx, ny]

        current_pos = tuple(self.agent_pos)

        if current_pos in self.food_positions:
            self.food_positions.remove(current_pos)
            self.score += 20

        if old_pos != self.agent_pos and current_pos in self.toxic_traps:
            self.score -= 15

        for op in self.opponents:
            move = random.choice(
                ["Up", "Down", "Left", "Right", "Stay"]
            )
            old_op = list(op)

            if move == "Up":
                op[1] += 1
            elif move == "Down":
                op[1] -= 1
            elif move == "Left":
                op[0] -= 1
            elif move == "Right":
                op[0] += 1

            if (op[0] < 0 or op[0] >= self.width or
                    op[1] < 0 or op[1] >= self.height or
                    tuple(op) in self.walls):
                op[:] = old_op

            if op == self.agent_pos:
                self.score -= 50
                self.collision = True

    def is_done(self):
        return (
            len(self.food_positions) == 0
            or self.steps >= 150
            or self.collision
        )


class GridGameGUI:
    def __init__(self, root, width=10, height=10,
                 num_food=12, num_opponents=2, walls=None):

        self.root = root
        self.root.title("IT3012 - Search Agents (Lab 03)")

        self.env = VisualGridHuntGame(
            width=width,
            height=height,
            num_food=num_food,
            num_opponents=num_opponents,
            custom_walls=walls
        )

        self.agent = SearchAgent()

        max_canvas_dim = 600
        self.cell_size = max(
            20,
            min(
                max_canvas_dim // self.env.width,
                max_canvas_dim // self.env.height
            )
        )

        self.canvas = tk.Canvas(
            root,
            width=self.env.width * self.cell_size,
            height=self.env.height * self.cell_size,
            bg="white"
        )
        self.canvas.pack()

        self.label = tk.Label(
            root,
            text="Score: 0 | Steps: 0",
            font=("Arial", 14)
        )
        self.label.pack(pady=10)

        self.btn = tk.Button(
            root,
            text="Start Simulation",
            command=self.run_loop,
            font=("Arial", 12)
        )
        self.btn.pack(pady=5)

        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")

        for x in range(self.env.width):
            for y in range(self.env.height):
                x1 = x * self.cell_size
                y1 = (self.env.height - 1 - y) * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                color = (
                    "#64748b"
                    if (x, y) in self.env.walls
                    else "#f1f5f9"
                )

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline="#cbd5e1"
                )

        for fx, fy in self.env.food_positions:
            offset = self.cell_size * 0.25
            x1 = fx * self.cell_size + offset
            y1 = (self.env.height - 1 - fy) * self.cell_size + offset

            self.canvas.create_oval(
                x1, y1,
                x1 + self.cell_size * 0.5,
                y1 + self.cell_size * 0.5,
                fill="#f59e0b"
            )

        for tx, ty in self.env.toxic_traps:
            offset = self.cell_size * 0.25
            x1 = tx * self.cell_size + offset
            y1 = (self.env.height - 1 - ty) * self.cell_size + offset

            self.canvas.create_oval(
                x1, y1,
                x1 + self.cell_size * 0.5,
                y1 + self.cell_size * 0.5,
                fill="purple"
            )

        for ox, oy in self.env.opponents:
            offset = self.cell_size * 0.2
            x1 = ox * self.cell_size + offset
            y1 = (self.env.height - 1 - oy) * self.cell_size + offset

            self.canvas.create_rectangle(
                x1, y1,
                x1 + self.cell_size * 0.6,
                y1 + self.cell_size * 0.6,
                fill="#990000"
            )

        ax, ay = self.env.agent_pos
        offset = self.cell_size * 0.15
        x1 = ax * self.cell_size + offset
        y1 = (self.env.height - 1 - ay) * self.cell_size + offset

        self.canvas.create_oval(
            x1, y1,
            x1 + self.cell_size * 0.7,
            y1 + self.cell_size * 0.7,
            fill="#000066"
        )

    def run_loop(self):
        self.btn.config(state="disabled")

        def step():
            if not self.env.is_done():
                percept = self.env.get_percept()
                action = self.agent.sense_and_act(percept)

                self.env.execute_action(action)
                self.draw_grid()

                self.label.config(
                    text=f"Score: {self.env.score} | "
                         f"Steps: {self.env.steps} | "
                         f"Algo: {self.agent.active_algo}"
                )

                self.root.after(150, step)

            else:
                text = (
                    f"Collision! Final Score: {self.env.score}"
                    if self.env.collision
                    else f"Finished! Final Score: {self.env.score}"
                )

                self.label.config(text=text)
                self.btn.config(state="normal")

        step()


if __name__ == "__main__":
    root = tk.Tk()
    app = GridGameGUI(
        root,
        width=12,
        height=12,
        num_food=5,
        num_opponents=0
    )
    root.mainloop()