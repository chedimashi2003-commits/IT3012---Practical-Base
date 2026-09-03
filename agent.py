from collections import deque
import heapq
import math
from logic_engine import KnowledgeBase

class SearchAgent:
    def __init__(self):
        self.plan = []
        self.active_algo = 'AStar'
        self.kb = KnowledgeBase()
        self.kb.tell_rule(['TargetVisible', 'HasDust'], 'SafeToEngage')
        self.kb.tell_rule(['SafeToEngage', 'BloodseekerMissing'], 'Retreat')

    def manhattan_distance(self, pos, goal):
        return abs(pos[0]-goal[0]) + abs(pos[1]-goal[1])

    def euclidean_distance(self, pos, goal):
        return math.sqrt((pos[0]-goal[0])**2 + (pos[1]-goal[1])**2)

    def get_neighbors(self, state, grid_size, walls):
        x, y = state
        w, h = grid_size
        directions = {
            "Up": (x,y+1), "Down": (x,y-1),
            "Left": (x-1,y), "Right": (x+1,y)
        }
        return [
            (a, (nx,ny), 1) for a,(nx,ny) in directions.items()
            if 0 <= nx < w and 0 <= ny < h and (nx,ny) not in walls
        ]

    def bfs_search(self, start, goal, grid_size, walls):
        frontier = deque([(start, [])])
        reached = {start}
        while frontier:
            state, path = frontier.popleft()
            if state == goal: return path
            for action, nxt, _ in self.get_neighbors(state, grid_size, walls):
                if nxt not in reached:
                    reached.add(nxt)
                    frontier.append((nxt, path+[action]))
        return []

    def dfs_search(self, start, goal, grid_size, walls):
        frontier = [(start, [])]
        reached = set()
        while frontier:
            state, path = frontier.pop()
            if state == goal: return path
            if state not in reached:
                reached.add(state)
                for action, nxt, _ in self.get_neighbors(state, grid_size, walls):
                    if nxt not in reached:
                        frontier.append((nxt, path+[action]))
        return []

    def ucs_search(self, start, goal, grid_size, walls):
        frontier = [(0, start, [])]
        reached = {}
        while frontier:
            cost, state, path = heapq.heappop(frontier)
            if state == goal: return path
            if state not in reached or cost < reached[state]:
                reached[state] = cost
                for action, nxt, step in self.get_neighbors(state, grid_size, walls):
                    new_cost = cost + step
                    if nxt not in reached or new_cost < reached.get(nxt, float('inf')):
                        heapq.heappush(frontier, (new_cost, nxt, path+[action]))
        return []

    def astar_search(self, start, goal, walls, grid_size, tile_facts=None):
        frontier = [(self.manhattan_distance(start, goal), 0, start, [])]
        reached = set()
        tile_facts = tile_facts or {}

        while frontier:
            f, g, state, path = heapq.heappop(frontier)
            if state == goal: return path
            if state in reached: continue
            reached.add(state)

            for action, nxt, step in self.get_neighbors(state, grid_size, walls):
                self.kb.clear_facts()
                for fact in tile_facts.get(nxt, []):
                    self.kb.tell_fact(fact)
                self.kb.forward_chain()

                if 'Retreat' in self.kb.facts:
                    continue

                if nxt not in reached:
                    new_g = g + step
                    new_f = new_g + self.manhattan_distance(nxt, goal)
                    heapq.heappush(frontier, (new_f, new_g, nxt, path+[action]))
        return []

    def sense_and_act(self, percept):
        if not self.plan:
            food = percept['all_food']
            if not food:
                return "Stay"

            start = percept['agent_pos']
            walls = set(percept['walls'])
            size = percept['grid_size']
            goal = min(
                food,
                key=lambda f: abs(f[0]-start[0]) + abs(f[1]-start[1])
            )

            if self.active_algo == 'BFS':
                self.plan = self.bfs_search(start, goal, size, walls)
            elif self.active_algo == 'DFS':
                self.plan = self.dfs_search(start, goal, size, walls)
            elif self.active_algo == 'UCS':
                self.plan = self.ucs_search(start, goal, size, walls)
            elif self.active_algo == 'AStar':
                self.plan = self.astar_search(
                    start, goal, walls, size,
                    percept.get('tile_facts', {})
                )

        return self.plan.pop(0) if self.plan else "Stay"


if __name__ == "__main__":
    agent = SearchAgent()
    print("Manhattan:", agent.manhattan_distance((0,0), (3,4)))
    print("Euclidean:", agent.euclidean_distance((0,0), (3,4)))