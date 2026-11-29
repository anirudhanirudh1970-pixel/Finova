
def dfs_search(graph, start):

    visited = set()
    result = []

    def explore(node):

        if node in visited:
            return

        visited.add(node)
        result.append(node)

        for neighbour in graph.get(node, []):
            explore(neighbour)

    explore(start)

    return result
