
def ao_star(graph, heuristics, start):

    solution = {}

    def solve(node):

        # Goal or terminal node
        if node not in graph or not graph[node]:
            return heuristics.get(node, 0)

        best_cost = float("inf")
        best_option = None

        # Each option is a group of AND-connected children.
        for option in graph[node]:

            total_cost = 0

            for child in option:
                total_cost += solve(child)

            if total_cost < best_cost:
                best_cost = total_cost
                best_option = option

        solution[node] = best_option

        return best_cost

    total_cost = solve(start)

    return solution, total_cost
