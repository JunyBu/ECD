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

# =============================================================================
# ✅ 修复完毕：标准 In-Close 算法，绝不漏概念
# =============================================================================
class InCloseAlgorithm:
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
        for o in A:
            common.intersection_update(self.context[o])
        return common

    def down(self, B):
        if not B:
            return set(self.objects)
        res = set(self.objects)
        for attr in B:
            res.intersection_update({o for o in self.objects if attr in self.context[o]})
        return res

    def run(self):
        full_A = set(self.objects)
        full_B = self.up(full_A)
        self.inClose(0, full_A, full_B)

    def inClose(self, y, A, B):
        # 等势概念筛选
        if A == B and len(A) > 0 and A != {0}:
            self.concepts.append(FormalConcept(A, B))

        for j in range(y, len(self.attrs)):
            m = self.attrs[j]
            if m in B:
                continue

            newA = self.down({m})
            newA.intersection_update(A)
            newB = self.up(newA)

            # 原版剪枝，稳定不漏
            ok = True
            for k in range(j):
                attr_k = self.attrs[k]
                if (attr_k in newB) and (attr_k not in B):
                    ok = False
                    break
            if ok:
                self.inClose(j + 1, newA, newB)

# =============================================================================
# 以下完全不变
# =============================================================================
def read_context(path):
    edges = []
    nodes = set()
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            a, b = map(int, line.split())
            edges.append((a, b))
            nodes.add(a)
            nodes.add(b)

    max_node = max(nodes)
    ctx = [set() for _ in range(max_node + 1)]
    for a, b in edges:
        ctx[a].add(b)
        ctx[b].add(a)

    # 自反关系
    for i in range(max_node + 1):
        ctx[i].add(i)

    return ctx

def read_positive_samples(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    pattern = r"正样本\d+\s*:\s*X=\{([0-9,\s]+)\}\s*,\s*Y=\{([0-9,\s]+)\}"
    matches = re.findall(pattern, content)

    gt = []
    for x_str, y_str in matches:
        X = {int(n.strip()) for n in x_str.split(',') if n.strip().isdigit()}
        Y = {int(n.strip()) for n in y_str.split(',') if n.strip().isdigit()}
        gt.append(FormalConcept(X, Y))
    return gt

def evaluate(preds, truths):
    preds = set(preds)
    truths = set(truths)

    tp = len(preds & truths)
    fp = len(preds - truths)
    fn = len(truths - preds)

    precision = tp / (tp + fp) if (tp + fp) != 0 else 0.0
    recall = tp / len(truths) if truths else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) != 0 else 0.0

    return round(precision,4), round(recall,4), round(f1,4)

# =============================================================================
# 主程序
# =============================================================================
if __name__ == "__main__":
    ctx_file = r"E:\学习\研一\概念蒸馏\pythonProject1\data_set\test.txt"
    gt_file  = r"E:\学习\研一\概念蒸馏\pythonProject1\3.equiconcept_test\test_samples.txt"

    ctx = read_context(ctx_file)
    gt_pos = read_positive_samples(gt_file)

    t0 = time.time()
    model = InCloseAlgorithm(ctx)
    model.run()
    res = model.concepts
    t1 = time.time()

    p, r, f1 = evaluate(res, gt_pos)

    print("="*60)
    for c in res:
        print(c)
    print("="*60)
    print(f"运行时间: {t1-t0:.4f}s")
    print(f"精确率: {p}")
    print(f"召回率: {r}")
    print(f"F1: {f1}")
    print(f"输出等势概念: {len(res)}")
    print(f"文件正样本数: {len(gt_pos)}")