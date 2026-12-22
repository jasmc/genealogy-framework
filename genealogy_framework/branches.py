"""Ancestral occurrence paths and recursive research units."""
from collections import defaultdict, deque
from .model import index, validate, status_of

def ancestry(data, root=None, interval=None, include_probable=False, max_depth=None, limit=100000):
    problems = validate(data)
    if problems:
        raise ValueError("\n".join(problems))
    root = root or data["root"]
    people = index(data,"people")
    if root not in people:
        raise ValueError("Select an existing root person")
    interval = data["branch_interval"] if interval is None else interval
    if type(interval) is not int or interval < 1:
        raise ValueError("branch interval must be positive")
    if max_depth is not None and max_depth < 0:
        raise ValueError("max_depth must be nonnegative")
    assertions = index(data,"assertions")
    parents = defaultdict(list)
    allowed = {"documented","probable"} if include_probable else {"documented"}
    for r in data["relationships"]:
        if r["kind"] == "parent" and r["parentage"] == "biological" and status_of(r, assertions) in allowed:
            parents[r["from"]].append((r["to"],r["id"],status_of(r, assertions)))
    for rs in parents.values():
        rs.sort()
    root_branch = "B:" + root
    branches = {root_branch: {"id":root_branch, "person":root, "generation":0,
                "parent":None, "occurrences":[], "children":[]}}
    occurrences, gaps = [], []
    queue = deque([(root, [root], [], root_branch, False)])
    while queue:
        if len(occurrences) >= limit:
            raise ValueError("Ancestral occurrence limit exceeded; restrict depth or raise explicit limit")
        person, path, rels, bid, provisional = queue.popleft()
        gen = len(path)-1
        oid = "/".join([root]+rels)
        if gen and gen % interval == 0:
            previous = bid
            bid = f"{previous}/{person}"
            if bid not in branches:
                branches[bid] = {"id":bid,"person":person,"generation":gen,
                                 "parent":previous,"occurrences":[],"children":[]}
                branches[previous]["children"].append(bid)
        occurrence = {"id":oid,"person":person,"generation":gen,"path":path,
                      "relationships":rels,"branch":bid,"provisional":provisional}
        occurrences.append(occurrence)
        if gen % interval == 0:
            branches[bid]["occurrences"].append(oid)
        if max_depth is not None and gen >= max_depth:
            continue
        ps = parents[person]
        if len(ps) < 2:
            gaps.append({"occurrence":oid,"person":person,"branch":bid,"generation":gen+1,
                         "missing_parent_positions":2-len(ps)})
        for parent, rid, state in ps:
            if parent in path:
                raise ValueError("cycle in ancestor paths")
            queue.append((parent, path+[parent], rels+[rid], bid, provisional or state=="probable"))
    counts = defaultdict(int)
    distinct = defaultdict(set)
    for o in occurrences:
        counts[o["generation"]] += 1
        distinct[o["generation"]].add(o["person"])
    repeated = defaultdict(list)
    for o in occurrences:
        repeated[o["person"]].append(o["id"])
    return {"root":root,"interval":interval,"branches":list(branches.values()),
            "occurrences":occurrences,"gaps":gaps,
            "generations":[{"generation":g,"positions":counts[g],"unique_people":len(distinct[g]),
                            "theoretical_binary_positions":2**g} for g in sorted(counts)],
            "repeated_ancestors":{k:v for k,v in repeated.items() if len(v)>1}}
