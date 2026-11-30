
import heapq
from database import get_all_deposits


def astar_search(graph, start, goal, heuristic):
    """Find the lowest-cost path using A*."""

    priority_queue = []
    heapq.heappush(
        priority_queue,
        (heuristic[start], 0, start)
    )

    came_from = {}
    cost_so_far = {start: 0}

    while priority_queue:
        _, current_cost, current = heapq.heappop(priority_queue)

        if current == goal:
            path = []

            while current in came_from:
                path.append(current)
                current = came_from[current]

            path.append(start)
            path.reverse()

            return path, cost_so_far[goal]

        if current_cost > cost_so_far[current]:
            continue

        for neighbor, edge_cost in graph.get(current, []):
            new_cost = current_cost + edge_cost

            if (
                neighbor not in cost_so_far
                or new_cost < cost_so_far[neighbor]
            ):
                cost_so_far[neighbor] = new_cost
                came_from[neighbor] = current

                priority = new_cost + heuristic[neighbor]

                heapq.heappush(
                    priority_queue,
                    (priority, new_cost, neighbor)
                )

    return None, float("inf")


def recommend_deposit(deposit_type, amount, tenure_months):
    """
    Find the highest-interest matching deposit
    using A* search.

    This is an educational prototype, not financial advice.
    """

    deposits = get_all_deposits()

    # Filter deposits according to user requirements
    eligible = []

    for deposit in deposits:
        if (
            deposit["deposit_type"].upper() == deposit_type.upper()
            and amount >= (deposit["minimum_amount"] or 0)
            and deposit["tenure_months"] == tenure_months
        ):
            eligible.append(deposit)

    if not eligible:
        return {
            "message": "No matching deposits found."
        }

    # Build a graph from the eligible database records
    highest_rate = max(
        deposit["interest_rate"] for deposit in eligible
    )

    graph = {
        "START": [],
        "GOAL": []
    }

    heuristic = {
        "START": 0,
        "GOAL": 0
    }

    deposit_nodes = {}

    for index, deposit in enumerate(eligible):
        node = f"DEPOSIT_{index}"

        # Lower cost means a higher interest rate
        cost = highest_rate - deposit["interest_rate"]

        graph["START"].append((node, cost))
        graph[node] = [("GOAL", 0)]

        heuristic[node] = 0
        deposit_nodes[node] = deposit

    # Run A* search
    path, total_cost = astar_search(
        graph,
        "START",
        "GOAL",
        heuristic
    )

    if path is None:
        return {"message": "No suitable deposit found."}

    best_node = path[1]
    best_deposit = deposit_nodes[best_node]

    return {
        "recommendation": best_deposit,
        "search_path": path,
        "search_cost": round(total_cost, 4),
        "verification_status": best_deposit["dicgc_status"],
        "message": (
            "Best matching deposit found. "
            "Check the bank's official terms before making a decision."
        )
    }


def calculate_fd_maturity(principal, annual_rate, tenure_months,
                           compounds_per_year=4):
    """
    Estimate cumulative FD maturity using compound interest.
    Assumes the rate remains constant.
    """

    principal = float(principal)
    annual_rate = float(annual_rate)
    tenure_months = int(tenure_months)

    if principal <= 0 or annual_rate < 0 or tenure_months <= 0:
        raise ValueError("Enter valid FD details.")

    years = tenure_months / 12
    rate = annual_rate / 100

    maturity = principal * (
        1 + rate / compounds_per_year
    ) ** (compounds_per_year * years)

    interest = maturity - principal

    return {
        "principal": round(principal, 2),
        "interest_earned": round(interest, 2),
        "maturity_amount": round(maturity, 2)
    }

def compare_fd_options(amount, tenure_months):
    """Compare all matching FD options from the database."""

    deposits = get_all_deposits()
    results = []

    for deposit in deposits:
        if (
            deposit["deposit_type"].upper() == "FD"
            and amount >= (deposit["minimum_amount"] or 0)
            and deposit["tenure_months"] == tenure_months
        ):
            calculation = calculate_fd_maturity(
                amount,
                deposit["interest_rate"],
                tenure_months
            )

            results.append({
                "bank_name": deposit["bank_name"],
                "interest_rate": deposit["interest_rate"],
                "verification": deposit["dicgc_status"],
                **calculation
            })

    return sorted(
        results,
        key=lambda item: item["maturity_amount"],
        reverse=True
    )
