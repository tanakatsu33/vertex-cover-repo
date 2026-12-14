import os


def minimum_cover(adj):
    active = 0
    for v, neighbors in enumerate(adj):
        if neighbors:
            active |= 1 << v
    if not active:
        return 0
    order = active.bit_count()
    if all(neighbors.bit_count() == order - 1 for neighbors in adj if neighbors):
        return order - 1

    # A feasible cover supplies the initial upper bound.
    remaining = active
    best = 0
    while remaining:
        degree = 0
        scan = remaining
        while scan:
            bit = scan & -scan
            scan ^= bit
            d = (adj[bit.bit_length() - 1] & remaining).bit_count()
            if d > degree:
                degree, chosen = d, bit
        if not degree:
            break
        remaining ^= chosen
        best += 1

    # A maximal independent set supplies a second, often tighter cover.
    remaining = active
    independent = 0
    while remaining:
        minimum = order
        scan = remaining
        while scan:
            bit = scan & -scan
            scan ^= bit
            neighbors = adj[bit.bit_length() - 1] & remaining
            degree = neighbors.bit_count()
            if degree < minimum:
                minimum, chosen, neighborhood = degree, bit, neighbors
                if degree <= 1:
                    break
        independent += 1
        remaining &= ~(chosen | neighborhood)
    best = min(best, order - independent)

    def search(mask, used):
        nonlocal best
        # A leaf can always be covered by its only neighbor.
        while True:
            scan = mask
            maximum = 0
            changed = False
            while scan:
                bit = scan & -scan
                scan ^= bit
                neighbors = adj[bit.bit_length() - 1] & mask
                degree = neighbors.bit_count()
                if degree == 0:
                    mask ^= bit
                elif degree == 1:
                    mask &= ~(bit | neighbors)
                    used += 1
                    changed = True
                    break
                elif degree > maximum:
                    maximum, vertex, neighborhood = degree, bit, neighbors
            if used >= best:
                return
            if not changed:
                break
        if not mask:
            best = used
            return
        size = mask.bit_count()
        if maximum == 2:
            # After leaf reduction every component here is a cycle.
            unseen = mask
            cost = used
            while unseen:
                frontier = unseen & -unseen
                length = 0
                while frontier:
                    unseen &= ~frontier
                    length += frontier.bit_count()
                    following = 0
                    while frontier:
                        bit = frontier & -frontier
                        frontier ^= bit
                        following |= adj[bit.bit_length() - 1]
                    frontier = following & unseen
                cost += (length + 1) // 2
            best = min(best, cost)
            return
        if maximum == size - 1:
            # Only declare a clique after checking every vertex.
            scan = mask
            while scan:
                bit = scan & -scan
                scan ^= bit
                if (adj[bit.bit_length() - 1] & mask).bit_count() != size - 1:
                    break
            else:
                best = min(best, used + size - 1)
                return

        # Every edge of a vertex-disjoint matching costs one vertex.
        scan = mask
        matching = 0
        while scan:
            bit = scan & -scan
            scan ^= bit
            neighbors = adj[bit.bit_length() - 1] & scan
            if neighbors:
                scan ^= neighbors & -neighbors
                matching += 1
        if used + matching >= best:
            return

        # Partition into cliques: at most one independent vertex per clique.
        scan = mask
        cliques = 0
        while scan:
            candidates = scan
            cliques += 1
            while candidates:
                bit = candidates & -candidates
                scan ^= bit
                candidates &= scan & adj[bit.bit_length() - 1]
        if used + size - cliques >= best:
            return
        search(mask ^ vertex, used + 1)
        if used + maximum < best:
            search(mask & ~(vertex | neighborhood), used + maximum)

    search(active, 0)
    return best


def solve():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    filename = next(name for name in os.listdir(input_dir) if name.endswith('.in'))
    with open(input_dir + '/' + filename, 'rb') as stream:
        numbers = iter(map(int, stream.read().split()))
    answers = []
    for _ in range(next(numbers)):
        n, m = next(numbers), next(numbers)
        adj = [0] * n
        for _ in range(m):
            u, v = next(numbers), next(numbers)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(minimum_cover(adj)))
    with open(output_dir + '/' + filename[:-3] + '.out', 'w') as stream:
        stream.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    solve()
