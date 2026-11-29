
from collections import deque


def bfs_search(graph, start):

    visited = set()
    queue = deque([start])
    result = []

    while queue:

        current = queue.popleft()

        if current not in visited:
            visited.add(current)
            result.append(current)

            for neighbour in graph.get(current, []):
                if neighbour not in visited:
                    queue.append(neighbour)

    return result
