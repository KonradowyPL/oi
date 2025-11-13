from typing import List, Tuple, Dict
from heapq import heappush, heappop

Pos = Tuple[int, int]
Move = Tuple[Pos, Pos]


def get_neighbors(r: int, c: int, n: int, allowDiagonals: bool) -> List[Pos]:
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if allowDiagonals:
        dirs += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    return [(r + dr, c + dc) for dr, dc in dirs if 0 <= r + dr < n and 0 <= c + dc < n]


def board_to_tuple(board: List[List[int]]) -> Tuple[Tuple[int, ...], ...]:
    return tuple(tuple(row) for row in board)


def tuple_to_board(state: Tuple[Tuple[int, ...], ...]) -> List[List[int]]:
    return [list(row) for row in state]


def heuristic(
    board_t: Tuple[Tuple[int, ...], ...], goal_pos: Dict[int, Pos], allowDiagonals: bool
) -> int:
    n = len(board_t)
    h = 0
    for r in range(n):
        for c in range(n):
            val = board_t[r][c]
            if val == 0:
                continue
            gr, gc = goal_pos[val]
            dr = abs(r - gr)
            dc = abs(c - gc)
            h += max(dr, dc) if allowDiagonals else dr + dc
    return h


def get_possible_swaps(
    board: List[List[int]], goal_pos: Dict[int, Pos], allowDiagonals: bool
) -> List[Move]:
    n = len(board)
    swaps = []
    blanks = [(r, c) for r in range(n) for c in range(n) if board[r][c] == 0]
    for br, bc in blanks:
        for nr, nc in get_neighbors(br, bc, n, allowDiagonals):
            val = board[nr][nc]
            if val == 0:
                continue
            # compute priority: is this tile closer to its goal by moving here?
            gr, gc = goal_pos.get(val, (nr, nc))
            old_dist = (
                max(abs(nr - gr), abs(nc - gc))
                if allowDiagonals
                else abs(nr - gr) + abs(nc - gc)
            )
            new_dist = (
                max(abs(br - gr), abs(bc - gc))
                if allowDiagonals
                else abs(br - gr) + abs(bc - gc)
            )
            priority = old_dist - new_dist  # positive if moving closer
            swaps.append(((nr, nc), (br, bc), priority))
    # sort by descending priority (move that makes progress first)
    swaps.sort(key=lambda x: -x[2])
    # return only the positions
    return [(a, b) for a, b, _ in swaps]


def solve_sliding_puzzle(
    start: List[List[int]],
    goal: List[List[int]],
    allowDiagonals: bool = False,
    max_states: int = 10000000,
) -> List[Move]:
    """Single solver for any n×n sliding puzzle with multiple blanks."""
    if len(start) != len(goal) or any(len(row) != len(goal) for row in start):
        raise ValueError("start and goal must be same-sized square grids")
    n = len(start)
    start_t = board_to_tuple(start)
    goal_t = board_to_tuple(goal)
    if start_t == goal_t:
        return []

    # Precompute goal positions
    goal_pos = {
        goal[r][c]: (r, c) for r in range(n) for c in range(n) if goal[r][c] != 0
    }

    # A* priority queue
    heap = []
    g_scores = {start_t: 0}
    f_start = heuristic(start_t, goal_pos, allowDiagonals)
    heappush(heap, (f_start, 0, start_t))
    came_from: Dict[
        Tuple[Tuple[int, ...], ...], Tuple[Tuple[Tuple[int, ...], ...], Move]
    ] = {}

    visited_count = 0
    visited_set = {start_t}

    while heap:
        f, g, state_t = heappop(heap)
        visited_count += 1
        if state_t == goal_t:
            # reconstruct moves
            moves: List[Move] = []
            cur = state_t
            while cur != start_t:
                prev, mv = came_from[cur]
                moves.append(mv)
                cur = prev
            moves.reverse()
            return moves

        board = tuple_to_board(state_t)
        for a, b in get_possible_swaps(board, goal_pos, allowDiagonals=allowDiagonals):
            new_board = [row[:] for row in board]
            ar, ac = a
            br, bc = b
            new_board[ar][ac], new_board[br][bc] = new_board[br][bc], new_board[ar][ac]
            new_t = board_to_tuple(new_board)
            tentative_g = g + 1
            if new_t not in g_scores or tentative_g < g_scores[new_t]:
                g_scores[new_t] = tentative_g
                h = heuristic(new_t, goal_pos, allowDiagonals)
                heappush(heap, (tentative_g + h, tentative_g, new_t))
                came_from[new_t] = (state_t, (a, b))
                visited_set.add(new_t)

        if visited_count > max_states:
            return []  # give up to avoid explosion

    return []  # unsolvable
