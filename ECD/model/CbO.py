import time
import re

class FormalConcept:
    def __init__(self, extent, intent):
        self.extent = frozenset(sorted(extent))
        self.intent = frozenset(sorted(intent))

    def __repr__(self):
        return f"(Ext={sorted(self.extent)}, Int={sorted(self.intent)})"

    def __eq__(self, other):
        return self.extent == other.extent and self.intent == other.intent

    def __hash__(self):
        return hash((self.extent, self.intent))

# ==================== CbO 算法（完全不变） ====================
class CbOAlgorithm:
    def __init__(self, context):
        self.context = context
        self.objects = list(range(len(context)))
        attrs = set()
        for row in context:
            attrs.update(row)
        self.attrs = sorted(attrs)
        self.concepts = []

    def up(self, A):
        if not A:
            return set(self.attrs)
        it = iter(A)
        common = set(self.context[next(it)])
        for obj in it:
            common.intersection_update(self.context[obj])
        return common

    def down(self, B):
        if not B:
            return set(self.objects)
        res = set()
        for obj in self.objects:
            if B.issubset(self.context[obj]):
                res.add(obj)
        return res

    def run(self):
        full_objs = set(self.objects)
        full_intent = self.up(full_objs)
        self.cbo(full_objs, full_intent, 0)
        return self.concepts

    def cbo(self, A, B, idx):
        if A == B and len(A) > 0 and A != {0}:
            self.concepts.append(FormalConcept(A, B))

        for j in range(idx, len(self.attrs)):
            a = self.attrs[j]
            if a in B:
                continue
            na = self.down({a})
            newA = A & na
            newB = self.up(newA)
            valid = True
            for k in range(j):
                ak = self.attrs[k]
                if (ak in B) != (ak in newB):
                    valid = False
                    break
            if valid:
                self.cbo(newA, newB, j+1)

# ==================== 读取形式背景（不变） ====================
def read_context(path):
    edges = []
    nodes = set()
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if not line: continue
            a, b = map(int, line.split())
            edges.append((a, b))
            nodes.add(a)
            nodes.add(b)
    max_node = max(nodes)
    ctx = [set() for _ in range(max_node + 1)]
    for a, b in edges:
        ctx[a].add(b)
        ctx[b].add(a)
    for i in range(max_node + 1):
        ctx[i].add(i)
    return ctx

# ==================== ✅ 修复：100% 正确读取正样本 ====================
def read_positive_samples(path):
    gt = []
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.read()

    # 匹配所有 正样本X Y
    pattern = re.compile(r"正样本\d+: X=\{([0-9, ]+)\}, Y=\{([0-9, ]+)\}")
    matches = pattern.findall(lines)

    for x_str, y_str in matches:
        x = list(map(int, x_str.split(',')))
        y = list(map(int, y_str.split(',')))
        gt.append(FormalConcept(x, y))

    return list(set(gt))

# ==================== 评估（不变） ====================
def evaluate(preds, truths):
    preds = set(preds)
    truths = set(truths)

    tp = len(preds & truths)
    fp = len(preds - truths)
    fn = len(truths - preds)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / len(truths) if truths else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return round(precision,4), round(recall,4), round(f1,4)

# ==================== 主程序 ====================
if __name__ == "__main__":
    ctx_file = r"E:\学习\研一\概念蒸馏\pythonProject1\data_set\aves-barn-swallow-contact-network.txt"
    gt_file = r"E:\学习\研一\概念蒸馏\pythonProject1\3.equiconcept_test\ave_samples.txt"

    ctx = read_context(ctx_file)
    gt_pos = read_positive_samples(gt_file)

    t0 = time.time()
    cbo = CbOAlgorithm(ctx)
    res = cbo.run()
    t1 = time.time()

    p, r, f1 = evaluate(res, gt_pos)

    print("="*60)
    for c in res:
        print(c)
    print("="*60)
    print(f"运行时间: {t1-t0:.6f}s")
    print(f"精确率: {p}")
    print(f"召回率: {r}")
    print(f"F1: {f1}")
    print(f"输出概念: {len(res)}")
    print(f"正样本总数: {len(gt_pos)}")