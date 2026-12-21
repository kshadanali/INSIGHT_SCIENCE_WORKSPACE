"""Beginner-friendly Computer Science starter script: linear vs. binary search."""


def linear_search(items: list[int], target: int) -> tuple[int, int]:
    """Scan items one by one. Returns (index_or_-1, steps_taken)."""
    steps = 0
    for index, value in enumerate(items):
        steps += 1
        if value == target:
            return index, steps
    return -1, steps


def binary_search(sorted_items: list[int], target: int) -> tuple[int, int]:
    """Halve the search interval each step on a sorted list. Returns (index_or_-1, steps)."""
    low = 0
    high = len(sorted_items) - 1
    steps = 0

    while low <= high:
        steps += 1
        # Midpoint avoids overflow habits from other languages and stays an integer
        mid = (low + high) // 2
        guess = sorted_items[mid]

        if guess == target:
            return mid, steps
        if guess < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1, steps


def main() -> None:
    # A sorted list of 1,000 even numbers: 0, 2, 4, ..., 1998
    data = list(range(0, 2000, 2))
    target = 1542

    lin_index, lin_steps = linear_search(data, target)
    bin_index, bin_steps = binary_search(data, target)

    print("=== Search Algorithm Comparison ===")
    print(f"Dataset size  : {len(data)} sorted integers")
    print(f"Target value  : {target}")
    print(f"Linear search : index = {lin_index}, steps = {lin_steps}  (O(n))")
    print(f"Binary search : index = {bin_index}, steps = {bin_steps}  (O(log n))")


if __name__ == "__main__":
    main()
