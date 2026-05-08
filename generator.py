import random


def _generate_add_problems(count, a_min, a_max, b_min, b_max, result_max, allow_carry):
    """Generate addition problems within constraints."""
    problems = []
    seen = set()

    # Collect all valid combinations
    candidates = []
    for a in range(a_min, a_max + 1):
        for b in range(b_min, b_max + 1):
            if a + b > result_max:
                continue
            key = (a, "+", b)
            if key in seen:
                continue
            ones_sum = (a % 10) + (b % 10)
            if not allow_carry and ones_sum >= 10:
                continue
            seen.add(key)
            candidates.append({"a": a, "op": "+", "b": b, "answer": a + b})

    if len(candidates) < count:
        count = len(candidates)

    return random.sample(candidates, count)


def _generate_sub_problems(count, a_min, a_max, b_min, b_max, allow_borrow):
    """Generate subtraction problems with non-negative results."""
    problems = []
    seen = set()

    candidates = []
    for a in range(a_min, a_max + 1):
        for b in range(b_min, a_max + 1):
            if a - b < 0:
                continue
            key = (a, "-", b)
            if key in seen:
                continue
            ones_borrow = (a % 10) < (b % 10)
            if not allow_borrow and ones_borrow:
                continue
            seen.add(key)
            candidates.append({"a": a, "op": "-", "b": b, "answer": a - b})

    if len(candidates) < count:
        count = len(candidates)

    return random.sample(candidates, count)


def _generate_mul_problems(count, a_min, a_max, b_min, b_max):
    """Generate multiplication problems within 九九表 range."""
    candidates = []
    seen = set()

    for a in range(a_min, a_max + 1):
        for b in range(b_min, b_max + 1):
            key = (a, "×", b)
            if key in seen:
                continue
            seen.add(key)
            candidates.append({"a": a, "op": "×", "b": b, "answer": a * b})

    if len(candidates) < count:
        count = len(candidates)

    return random.sample(candidates, count)


def _distribute_counts(total, enabled_types):
    """Distribute total count evenly among enabled types, returns dict."""
    n = len(enabled_types)
    base = total // n
    dist = {t: base for t in enabled_types}
    remainder = total - base * n
    # Assign remainder to first few types
    for i, t in enumerate(enabled_types):
        if i < remainder:
            dist[t] += 1
    return dist


def generate_problems(params):
    """
    params dict keys:
        add_enabled, sub_enabled, mul_enabled: bool
        add_min, add_max, add_carry: int, int, bool
        sub_min, sub_max, sub_borrow: int, int, bool
        mul_a_min, mul_a_max, mul_b_min, mul_b_max: int
        total_count: int
    Returns list of dicts: {"a": int, "op": str, "b": int, "answer": int}
    """
    enabled_types = []
    if params.get("add_enabled"):
        enabled_types.append("add")
    if params.get("sub_enabled"):
        enabled_types.append("sub")
    if params.get("mul_enabled"):
        enabled_types.append("mul")

    if not enabled_types:
        return []

    dist = _distribute_counts(params["total_count"], enabled_types)

    all_problems = []

    if "add" in dist:
        result_max = params.get("add_max", 20) + params.get("add_max", 20)
        all_problems.extend(
            _generate_add_problems(
                dist["add"],
                params.get("add_min", 1),
                params.get("add_max", 20),
                params.get("add_min", 1),
                params.get("add_max", 20),
                result_max,
                params.get("add_carry", True),
            )
        )

    if "sub" in dist:
        all_problems.extend(
            _generate_sub_problems(
                dist["sub"],
                params.get("sub_min", 1),
                params.get("sub_max", 20),
                params.get("sub_min", 1),
                params.get("sub_max", 20),
                params.get("sub_borrow", True),
            )
        )

    if "mul" in dist:
        all_problems.extend(
            _generate_mul_problems(
                dist["mul"],
                params.get("mul_a_min", 1),
                params.get("mul_a_max", 9),
                params.get("mul_b_min", 1),
                params.get("mul_b_max", 9),
            )
        )

    random.shuffle(all_problems)

    # Trim if we generated more than needed (shouldn't happen, but safety)
    return all_problems[: params["total_count"]]
