import time
from itertools import chain, combinations


# 生成所有子集
def all_subsets(iterable):
    s = list(iterable)
    return chain.from_iterable(combinations(s, k) for k in range(len(s) + 1))


# 你定义的正确闭包
def closure(X, relation, universe):
    res = set()
    for y in universe:
        valid = True
        for x in X:
            if (x, y) not in relation:
                valid = False
                break
        if valid:
            res.add(y)
    return res


# ====================== 主程序 ======================
if __name__ == "__main__":
    start_time = time.time()  # 开始计时
    file_path = "formal_context.txt"
    nodes = set()
    edges = []

    # 读取文件
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            u, v = map(int, line.split())
            edges.append((u, v))
            nodes.add(u)
            nodes.add(v)
    nodes = sorted(nodes)

    # 构建正确关系：自环 + 双向
    rel = set()
    # 自己和自己相连
    for num in nodes:
        rel.add((num, num))
    # 文件边双向
    for u, v in edges:
        rel.add((u, v))
        rel.add((v, u))

    # 找等势概念
    result = []
    for subset in all_subsets(nodes):
        X = set(subset)
        if len(X) == 0:
            continue

        B = closure(X, rel, nodes)
        XX = closure(B, rel, nodes)

        if XX == X and X == B:
            result.append(sorted(X))

    # 去重排序
    final = sorted(list({tuple(i) for i in result}))
    end_time = time.time()  # 结束计时

    # 输出结果
    print("=" * 60)
    print(f"共找到 {len(final)} 个等势概念")
    print("=" * 60)
    for idx, item in enumerate(final, 1):
        print(f"正样本{idx}: X={list(item)}, Y={list(item)}")

    print("=" * 60)
    print(f"运行时间：{end_time - start_time:.6f} 秒")