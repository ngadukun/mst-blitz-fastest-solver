"""Minimum spanning tree total weight, tuned for speed.

Reads the only file in /input and writes the answer to the matching
file in /output.

Kruskal's algorithm, with the constant factors squeezed:

* One C-level pass parses every integer (``map(int, data.split())``);
  strided slices then split the flat list into endpoint and weight
  columns, also in C.
* Edges are ordered by sorting their indices with the weight column
  as the key.  Benchmarked against sorting (weight, u, v) tuples,
  packed single-integer keys, byte-string weights and weight
  bucketing, index sorting was fastest on every graph shape tried
  (sparse, dense, equal weights, chain, star, disconnected, loops
  and repeated edges, zero/huge weights): the sort compares plain
  ints and never builds a tuple per edge.
* The scan uses union-find with path halving and union by size,
  inlined in the loop, and stops the moment n - 1 edges are taken,
  so a dense graph whose tree closes early never touches the heavy
  tail.  Loops and repeated edges fall out naturally: their ends
  are already in one component.
"""

import os


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    if n == 1:
        return 0
    m = nums[1]
    if m < n - 1:
        return -1
    # Edge i sits at nums[2 + 3i], nums[3 + 3i], nums[4 + 3i].
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    del nums
    order = sorted(range(m), key=ws.__getitem__)

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        # Find u's root, halving the path as we go.
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru == rv:
            continue
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        total += ws[i]
        taken += 1
        if taken == need:
            return total
    return -1


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answer = solve(data)
    with open("/output/" + name[:-2] + "out", "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
