import math
import time
import random
from shishi import update_new, greedy_set_cover1, greedy_set_cover
# import pulp


def dynamic_add(intersections, row_num, new_row):
    """动态生成新矩阵的特定概念约简"""

    new_intersections = intersections[:]
    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    # print(new_set)
    alr_set = set()
    for t_set in intersections:
        common_set = t_set & new_set
        if common_set:
            set1 = set(common_set)
            set1.add(row_num + 1)
            if common_set == t_set:
                new_intersections[new_intersections.index(t_set)] = set1
            else:

                if set1 not in new_intersections:
                    new_intersections.append(set1)
            for i in common_set:
                alr_set.add(i)
    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    # print("new_intersections", new_intersections)
    intersections_dict = {}
    for i in range(1, row_num + 2):  # 假设最多有5个元素的交集
        intersections_dict[i] = []
    for t in new_intersections:
        intersections_dict[len(t)].append(t)
    # print(intersections_dict)
    new = []
    for i in range(1, row_num + 2):  # 1到新行数,都要遍历，因为加的是s2
        # print(i)
        for s1 in intersections_dict[i]:
            # print(s1)
            is_true_subset = False
            for j in range(i + 1, row_num + 2):
                for s2 in intersections_dict[j]:
                    if s1.issubset(s2):
                        is_true_subset = True
                        break
                if is_true_subset:
                    break
            if not is_true_subset:
                new.append(s1)

    for i in surplus_set:
        new.append({i, row_num + 1})

    return new


def dynamic_add_3(intersections, row_num, new_row):
    """动态生成新矩阵的特定概念约简, 最终版"""

    A1 = []
    A2 = []
    A_1 = []
    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    # print(new_set)
    alr_set = set()
    for t_set in intersections:
        common_set = t_set & new_set
        if common_set:
            set1 = set(common_set)
            set1.add(row_num + 1)
            if common_set == t_set:
                A1.append(set1)
            else:
                A2.append(t_set)
                if set1 not in A_1:
                    A_1.append(set1)
            for i in common_set:
                alr_set.add(i)
        else:
            A2.append(t_set)
    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    # print("surplus_set",surplus_set)
    # print("new_intersections", new_intersections)
    intersections_dict = {}
    for i in range(1, row_num + 2):  # 假设最多有5个元素的交集
        intersections_dict[i] = []
    sum = A1 + A_1
    for t in sum:
        intersections_dict[len(t)].append(t)
    A3 = []
    for i in range(1, row_num + 2):  # 1到新行数,都要遍历，因为加的是s2
        for s1 in intersections_dict[i]:
            is_true_subset = False
            if s1 in A1:
                continue
            for j in range(i + 1, row_num + 2):
                for s2 in intersections_dict[j]:
                    if s1.issubset(s2):
                        is_true_subset = True
                        break
                if is_true_subset:
                    break
            if not is_true_subset:
                A3.append(s1)

    for i in surplus_set:
        A3.append({i, row_num + 1})
    SC_n_1 = A2 + A3 + A1

    return SC_n_1


def dynamic_add_1(intersections, row_num, new_row):
    """动态生成新矩阵的特定概念约简"""

    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    alr_set = set()
    new_intersections = intersections.copy()

    # 使用集合操作来处理重叠
    for i, t_set in enumerate(intersections):
        common_set = t_set & new_set
        if common_set:
            if common_set == t_set:
                common_set |= {row_num + 1}
                new_intersections[i] = common_set
            else:
                common_set |= {row_num + 1}
                if common_set not in new_intersections:
                    new_intersections.append(common_set)
            for i in common_set:
                alr_set.add(i)

    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    for i in surplus_set:
        new_intersections.append({i, row_num + 1})
    # print("new_intersections", new_intersections)
    intersections_dict = {}
    for i in range(1, row_num + 2):  # 假设最多有5个元素的交集
        intersections_dict[i] = []
    for t in new_intersections:
        intersections_dict[len(t)].append(t)
    # print(intersections_dict)
    new = []
    for i in range(1, row_num + 2):  # why？
        for s1 in intersections_dict[i]:
            # print(s1)
            is_true_subset = False
            for j in range(i + 1, row_num + 2):
                # print(j)
                for s2 in intersections_dict[j]:
                    if s1.issubset(s2):
                        is_true_subset = True
                        break
                if is_true_subset:
                    break
            if not is_true_subset:
                new.append(s1)

    return new


# def dynamic_add_1(intersections, row_num, new_row):
#     """动态生成新矩阵的特定概念约简"""
#
#     new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
#     alr_set = set()
#     new_intersections = intersections.copy()
#
#     # 使用集合操作来处理重叠
#     for i, t_set in enumerate(intersections):
#         common_set = t_set & new_set
#         if common_set:
#             if common_set == t_set:
#                 common_set |= {row_num + 1}
#                 new_intersections[i] = common_set
#             else:
#                 common_set |= {row_num + 1}
#                 if common_set not in new_intersections:
#                     new_intersections.append(common_set)
#             for i in common_set:
#                 alr_set.add(i)
#
#     alr_set.add(row_num + 1)
#     surplus_set = new_set - alr_set
#
#     for i in surplus_set:
#         new_intersections.append({i, row_num + 1})
#
#     # print("new_intersections", new_intersections)
#     intersections_dict = {}
#     for t in new_intersections:
#         len_t = len(t)
#         intersections_dict.setdefault(len_t, []).append(t)
#
#     new = []
#
#     for i in range(1, row_num + 2):
#         for s1 in intersections_dict.get(i, []):
#             is_true_subset = False
#             for j in range(i + 1, row_num + 2):
#                 for s2 in intersections_dict.get(j, []):
#                     if s1.issubset(s2):
#                         is_true_subset = True
#                         break
#                 if is_true_subset:
#                     break
#             if not is_true_subset:
#                 # print(s1)
#                 new.append(s1)
#     return new


def dynamic_add_2(intersections, row_num, new_row):
    """动态生成新矩阵的特定概念约简,有点不对，直接pass"""

    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    alr_set = set()
    sur_set = []
    new_intersections = intersections.copy()

    # 使用集合操作来处理重叠
    for i, t_set in enumerate(intersections):
        common_set = t_set & new_set
        if common_set:
            if common_set == t_set:
                common_set |= {row_num + 1}
                new_intersections[i] = common_set
                for i in common_set:
                    common_set |= {row_num + 1}
                    alr_set.add(i)
            else:
                common_set |= {row_num + 1}
                sur_set.append(common_set)

    for common_set in sur_set:
        # print("old",new_intersections)
        # print("common_set",common_set)
        new_intersections = update_new(new_intersections, common_set)
        # print("new",new_intersections)
        for i in common_set:
            alr_set.add(i)

    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set

    for i in surplus_set:
        new_intersections.append({i, row_num + 1})

    return new_intersections


def static_wei(intersections, row_num, new_row):
    """动态生成概念约简后,静态生成最小伪等势概念约简"""

    new_intersections = intersections[:]
    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    # print(new_set)
    alr_set = set()
    for t_set in intersections:
        common_set = t_set & new_set
        if common_set:
            set1 = set(common_set)
            set1.add(row_num + 1)
            if common_set == t_set:
                new_intersections[new_intersections.index(t_set)] = set1
            else:
                if set1 not in new_intersections:
                    new_intersections.append(set1)
            for i in common_set:
                alr_set.add(i)
    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    for i in surplus_set:
        new_intersections.append({i, row_num + 1})
    # print("new_intersections", new_intersections)
    intersections_dict = {}
    for i in range(1, row_num + 2):  # 假设最多有5个元素的交集
        intersections_dict[i] = []
    for t in new_intersections:
        intersections_dict[len(t)].append(t)
    # print(intersections_dict)
    equation = []
    for i in range(1, row_num + 2):  # 1到新行数,都要遍历，因为加的是s2
        # print(i)
        for s1 in intersections_dict[i]:
            # print(s1)
            is_true_subset = False
            for j in range(i + 1, row_num + 2):
                for s2 in intersections_dict[j]:
                    if s1.issubset(s2):
                        is_true_subset = True
                        break
                if is_true_subset:
                    break
            if not is_true_subset:
                equation.append(s1)

    return equation


def dynamic_add1(intersections, row_num, new_row):
    """動態添加信息,最初版本，伪等势概念约简，对于未添加元素直接补新行添加伪等势概念"""

    new_intersections = intersections[:]
    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    # print(new_set)
    alr_set = set()
    for t_set in intersections:
        if t_set <= new_set:
            set1 = set(t_set)
            set1.add(row_num + 1)
            new_intersections[new_intersections.index(t_set)] = set1
            for i in t_set:
                alr_set.add(i)
    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    for i in surplus_set:
        new_intersections.append({i, row_num + 1})
    return new_intersections


def dynamic_add2(intersections, row_num, new_row):
    """動態添加信息,最初版本，伪等势概念约简，对于未添加元素无顺序进行交集操作，其余元素直接补新行添加伪等势概念"""

    new_intersections = intersections[:]
    temp = intersections[:]
    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    # print(new_set)
    alr_set = set()
    for t_set in intersections:
        if t_set <= new_set:
            set1 = set(t_set)
            set1.add(row_num + 1)
            new_intersections[new_intersections.index(t_set)] = set1
            for i in t_set:
                alr_set.add(i)
            temp.remove(t_set)
    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    # print(surplus_set)
    for t in temp:
        a = t & surplus_set
        # print(a)
        if a:
            set1 = set(a)
            set1.add(row_num + 1)
            new_intersections.append(set1)
            for i in a:
                surplus_set.remove(i)
    for i in surplus_set:
        new_intersections.append({i, row_num + 1})
    return new_intersections


def dynamic_add3(intersections, row_num, new_row):
    """对于未处理元素，按照交集大小排序，优先选择交集数量多的元素，并不断更新未处理元素集合"""
    new_intersections = intersections[:]
    temp = []
    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    alr_set = set()
    for t_set in intersections:
        sset = t_set & new_set
        if sset:
            if sset == t_set:
                set1 = set(t_set)
                set1.add(row_num + 1)
                new_intersections[new_intersections.index(t_set)] = set1
                for i in t_set:
                    alr_set.add(i)
            else:
                temp.append(sset)
    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    temp1 = [set([i]) for i in surplus_set]
    temp += temp1
    res = greedy_set_cover(surplus_set, temp, row_num + 1)
    new_intersections += res
    return new_intersections


# def dynamic_add4(intersections, row_num, new_row):
#     """对于未处理元素，按照交集大小排序，优先选择交集数量多的元素，并不断更新未处理元素集合"""
#     new_intersections = intersections[:]
#     temp = []
#     g1 = set()
#     new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
#     alr_set = set()
#     for t_set in intersections:
#         sset = t_set & new_set
#         if sset:
#             for i in sset:
#                 g1.add(i)
#             if sset == t_set:
#                 for i in sset:
#                     alr_set.add(i)
#                 set1 = set(t_set)
#                 set1.add(row_num + 1)
#                 new_intersections[new_intersections.index(t_set)] = set1
#             else:
#                 temp.append(sset)
#     g1.add(row_num + 1)
#     g2 = new_set - g1
#     temp1 = [set([i]) for i in g2]
#     temp += temp1
#     alr_set.add(row_num + 1)
#     surplus_set = new_set - alr_set
#     res = greedy_set_cover(surplus_set, temp, row_num + 1)
#     new_intersections += res
#     return new_intersections


def dynamic_add4(intersections, row_num, new_row):
    """对于未处理元素，按照交集大小排序，优先选择交集数量多的元素，并不断更新未处理元素集合"""
    new_intersections = intersections[:]
    temp = []
    g1 = set()
    new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
    alr_set = set()
    for t_set in intersections:
        sset = t_set & new_set
        if sset:
            if sset == t_set:
                for i in sset:
                    alr_set.add(i)
                    g1.add(i)
                set1 = set(t_set)
                set1.add(row_num + 1)
                new_intersections[new_intersections.index(t_set)] = set1
            else:
                for i in sset:
                    g1.add(i)
                temp.append(sset)
    g1.add(row_num + 1)
    g2 = new_set - g1
    temp1 = [set([i]) for i in g2]
    temp += temp1
    alr_set.add(row_num + 1)
    surplus_set = new_set - alr_set
    res = greedy_set_cover(surplus_set, temp, row_num + 1)
    new_intersections += res
    return new_intersections


# def find_selected_subsets(a, b, k):
#     # 计算集合a的元素数量
#     total_elements_in_a = len(a)
#
#     # 创建整数线性规划问题
#     problem = pulp.LpProblem("Set_Coverage_Problem", pulp.LpMinimize)
#     # 解决问题
#
#     # 创建二进制变量，表示是否选择集合b中的每个子集
#     x = []
#     for i in range(len(b)):
#         x.append(pulp.LpVariable(f'x{i}', cat=pulp.LpBinary))
#
#     # 创建目标函数，最小化选择的集合数量
#     problem += pulp.lpSum(x[i] for i in range(len(b)))
#
#     # 创建约束条件，确保a中的每个元素都被覆盖
#     for element in a:
#         problem += pulp.lpSum(x[i] for i in range(len(b)) if element in b[i]) >= 1
#
#     # 添加额外约束条件，确保所选子集的元素数量之和等于集合a的元素数量
#     problem += pulp.lpSum(len(b[i]) * x[i] for i in range(len(b))) == total_elements_in_a
#
#     # 解决问题
#     # problem.solve()
#
#     problem.solve(pulp.PULP_CBC_CMD(msg=False))
#
#     # 输出结果
#     if problem.status == pulp.LpStatusOptimal:
#         selected_subsets = []
#         for i in range(len(b)):
#             if pulp.value(x[i]) == 1:
#                 b[i].add(k)
#                 selected_subsets.append(b[i])
#         # print("所选的子集为：", selected_subsets)
#         return selected_subsets
#     else:
#         print("无法找到最优解")
#         return None


# def dynamic_add4(intersections, row_num, new_row):
#     """对于未处理元素，用整数规划选择一个最优组合"""
#     new_intersections = intersections[:]
#     temp = []
#     new_set = {index + 1 for index, value in enumerate(new_row) if value == '1'}
#     # print(new_set)
#     alr_set = set()
#     for t_set in intersections:
#         sset = t_set & new_set
#         if sset:
#             if sset == t_set:
#                 set1 = set(t_set)
#                 set1.add(row_num + 1)
#                 new_intersections[new_intersections.index(t_set)] = set1
#                 for i in t_set:
#                     alr_set.add(i)
#             else:
#                 n = len(sset)
#                 for i in range(1, 2 ** n):
#                     new_subset = set()
#                     for j in range(n):
#                         if (i >> j) & 1:
#                             new_subset.add(list(sset)[j])
#                     temp.append(new_subset)
#     alr_set.add(row_num + 1)
#     surplus_set = new_set - alr_set
#     temp1 = [set([i]) for i in surplus_set]
#     # print("temp1",temp1)
#     temp += temp1
#     # print("temp",temp)
#
#     unique_temp = list(set(map(frozenset, temp)))
#     # 将集合再转换为列表
#     unique_temp = list(map(set, unique_temp))
#     # print("surplus_set",surplus_set)
#     # print("unique_temp",unique_temp)
#     # res = greedy_set_cover1(surplus_set, unique_temp, row_num + 1)
#
#     res = find_selected_subsets(surplus_set, unique_temp, row_num + 1)
#     new_intersections += res
#     # print(new_intersections)
#     return new_intersections


def generate_symmetric_matrix(n):
    """随机生成n维对称矩阵"""
    matrix = [[0] * n for _ in range(n)]  # 创建空矩阵

    for i in range(n):
        for j in range(i, n):  # 仅生成上三角部分
            if i == j:
                matrix[i][j] = 1  # 对角线元素为1
            else:
                random_value = random.randint(0, 1)  # 生成随机值
                matrix[i][j] = random_value
                matrix[j][i] = random_value  # 赋值到对应的下三角位置

    return matrix

import random

def generate_symmetric_matrix1(n, sparsity):
    """随机生成n维稀疏对称矩阵，0的占比为sprsity"""
    matrix = [[0] * n for _ in range(n)]  # 创建空矩阵

    for i in range(n):
        for j in range(i, n):  # 仅生成上三角部分
            if i == j:
                matrix[i][j] = 1  # 对角线元素为1
            else:
                random_value = 1 if random.random() > sparsity else 0  # 根据稀疏度生成随机值
                matrix[i][j] = random_value
                matrix[j][i] = random_value  # 赋值到对应的下三角位置

    return matrix



def recover(old_matrix, matrix_list):
    # 根据集合的意义，还原矩阵
    # 创建一个二维列表，用于存储矩阵元素
    num = len(old_matrix)
    matrix = [[1 if i == j else 0 for i in range(num)] for j in range(num)]
    sum = 0
    for a in matrix_list:
        sum += math.comb(len(a), 2)
        for i in a:
            for j in a:
                matrix[i - 1][j - 1] = 1
    if old_matrix == matrix:
        # print("恢复的关系数为:", sum)
        # print("恢复成功！")
        return sum
    else:
        # print(matrix)
        print("恢复失败！")
        return None


def recover_bool(old_matrix, matrix_list):
    # 根据集合的意义，还原矩阵
    # 创建一个二维列表，用于存储矩阵元素
    num = len(old_matrix)
    matrix = [[1 if i == j else 0 for i in range(num)] for j in range(num)]
    for a in matrix_list:
        for i in a:
            for j in a:
                matrix[i - 1][j - 1] = 1
    if old_matrix == matrix:
        return True
    else:
        return False


def static(equation):
    """equation的所有子集构成的集合"""
    temp = []
    for sset in equation:
        n = len(sset)
        for i in range(1, 2 ** n):
            new_subset = set()
            for j in range(n):
                if (i >> j) & 1:
                    new_subset.add(list(sset)[j])
            temp.append(new_subset)

    unique_temp = list(set(map(frozenset, temp)))
    # 将集合再转换为列表
    unique_temp = list(map(set, unique_temp))

    return unique_temp


def find_smallest_matrix_list(old_matrix, matrix_list):
    """在子集 集合中找出最小伪等势概念集合"""

    min_combination = None
    min_combination_size = float('inf')

    # 使用位掩码遍历所有可能的集合组合
    n = len(matrix_list)
    for mask in range(1 << n):
        selected_matrices = [matrix_list[i] for i in range(n) if (mask & (1 << i)) != 0]

        if recover_bool(old_matrix, selected_matrices) == 1 and len(selected_matrices) < min_combination_size:
            min_combination = selected_matrices
            min_combination_size = len(selected_matrices)

    return min_combination


if __name__ == "__main__":
    # 测试示例
    # matrix = [[1, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1,0,0,1],
    #           [1, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1,0,0,0],
    #           [1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1,1,0,0],
    #           [0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 1, 0,0,0,0],
    #           [0, 0, 0, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1,0,0,0],
    #           [1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0,0,0,0],
    #           [1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1, 1, 0,0,0,0],
    #           [0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0,0,0,0],
    #           [1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 1, 0, 0, 1,0,0,0],
    #           [1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 1,0,0,0],
    #           [1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 1,0,0,0],
    #           [1, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1,0,0,0],
    #           [1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1,0,0,0],
    #           [1, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1,0,0,0],
    #           [1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0,0,0,0],
    #           [0, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 1,0,0,0],
    #           [1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1,0,0,0],
    #           [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,1,1,0],
    #           [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,1,1,1],
    #           [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,0,1,1]]
    # matrix = [
    #     [1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1,
    #      1, 0, 0],
    #     [0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1,
    #      0, 1, 0],
    #     [1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0,
    #      1, 1, 0],
    #     [0, 0, 1, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0,
    #      0, 1, 0],
    #     [1, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0,
    #      1, 1, 1],
    #     [0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 1,
    #      0, 1, 0],
    #     [1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1,
    #      0, 1, 0],
    #     [1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1,
    #      0, 1, 0],
    #     [1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1,
    #      1, 1, 0],
    #     [1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1,
    #      0, 0, 1],
    #     [1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0,
    #      0, 1, 1],
    #     [0, 1, 0, 1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0,
    #      1, 1, 0],
    #     [1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 1,
    #      0, 1, 1],
    #     [0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0,
    #      1, 0, 0],
    #     [1, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0,
    #      0, 1, 0],
    #     [1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1,
    #      1, 0, 0],
    #     [1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 0, 1, 0, 0, 1, 0, 1, 0,
    #      1, 0, 1],
    #     [0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0,
    #      0, 0, 0],
    #     [1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0,
    #      1, 1, 1],
    #     [1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0,
    #      0, 1, 1],
    #     [1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 0,
    #      0, 1, 0],
    #     [0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0,
    #      1, 1, 1],
    #     [1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0,
    #      0, 1, 0],
    #     [1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1,
    #      1, 1, 0],
    #     [0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 1,
    #      1, 0, 0],
    #     [1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1,
    #      0, 0, 0],
    #     [1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0,
    #      0, 1, 0],
    #     [1, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1,
    #      0, 0, 0],
    #     [0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1,
    #      1, 1, 0],
    #     [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 0, 0, 0,
    #      1, 0, 1],
    #     [1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0,
    #      1, 1, 1],
    #     [0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0,
    #      1, 1, 0],
    #     [1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0,
    #      0, 0, 0],
    #     [0, 1, 0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1,
    #      0, 1, 0],
    #     [0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0,
    #      1, 0, 1],
    #     [1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0,
    #      1, 1, 0],
    #     [1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 1,
    #      1, 1, 0],
    #     [1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1, 1,
    #      1, 0, 1],
    #     [0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1,
    #      0, 1, 0],
    #     [0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0,
    #      1, 0, 1]]
    # matrix = [[1, 0, 1, 0, 1, 1, 1, 1, 0, 0],
    #           [0, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    #           [1, 1, 1, 1, 0, 0, 0, 1, 1, 1],
    #           [0, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    #           [1, 1, 0, 1, 1, 0, 0, 1, 0, 0],
    #           [1, 1, 0, 1, 0, 1, 0, 0, 0, 1],
    #           [1, 0, 0, 1, 0, 0, 1, 0, 0, 1],
    #           [1, 1, 1, 1, 1, 0, 0, 1, 0, 0],
    #           [0, 0, 1, 0, 0, 0, 0, 0, 1, 1],
    #           [0, 1, 1, 0, 0, 1, 1, 0, 1, 1]]
    # matrix = [[1, 1, 1, 0, 1, 0, 0],
    #           [1, 1, 1, 1, 1, 1, 0],
    #           [1, 1, 1, 0, 0, 0, 1],
    #           [0, 1, 0, 1, 0, 0, 1],
    #           [1, 1, 0, 0, 1, 1, 0],
    #           [0, 1, 0, 0, 1, 1, 1],
    #           [0, 0, 1, 1, 0, 1, 1]]
    # matrix = [
    #     [1, 1, 0, 1, 0, 0],
    #     [1, 1, 0, 0, 1, 0],
    #     [0, 0, 1, 1, 0, 0],
    #     [1, 0, 1, 1, 0, 0],
    #     [0, 1, 0, 0, 1, 0],
    #     [0, 0, 0, 0, 0, 1]
    # ]
    # matrix = [
    #     [1, 0, 0, 1, 0],
    #     [0, 1, 0, 1, 1],
    #     [1, 1, 1, 0, 1],
    #     [0, 0, 1, 1, 0],
    #     [0, 1, 1, 1, 1]
    # ]
    # matrix = [[1, 0, 0, 1, 1, 0, 0, 1], [0, 1, 1, 1, 0, 0, 1, 1], [0, 1, 1, 0, 0, 0, 1, 0], [1, 1, 0, 1, 1, 1, 0, 0], [1, 0, 0, 1, 1, 1, 1, 0], [0, 0, 0, 1, 1, 1, 1, 0], [0, 1, 1, 0, 1, 1, 1, 0], [1, 1, 0, 0, 0, 0, 0, 1]]
    # matrix = [[1, 1, 0, 1, 0, 1, 1, 1],
    #           [1, 1, 0, 1, 0, 0, 0, 0],
    #           [0, 0, 1, 0, 0, 0, 0, 1],
    #           [1, 1, 0, 1, 0, 1, 0, 0],
    #           [0, 0, 0, 0, 1, 0, 0, 1],
    #           [1, 0, 0, 1, 0, 1, 1, 1],
    #           [1, 0, 0, 0, 0, 1, 1, 1],
    #           [1, 0, 1, 0, 1, 1, 1, 1]]
    # matrix = [[1, 1, 0, 1, 0, 1], [1, 1, 0, 0, 1, 1], [0, 0, 1, 0, 0, 1], [1, 0, 0, 1, 0, 1], [0, 1, 0, 0, 1, 1], [1, 1, 1, 1, 1, 1]]
    #
 #    matrix=[[1, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
 # [1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1],
 # [1, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
 # [0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 0],
 # [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 1, 1, 1, 0],
 # [0, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
 # [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0],
 # [1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 0, 0],
 # [0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
 # [1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0],
 # [0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 0],
 # [0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
 # [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 0],
 # [0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0, 0, 1, 1],
 # [0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1],
 # [0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0],
 # [0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0],
 # [0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0],
 # [0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0],
 # [1, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 0],
 # [0, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1],
 # [0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0],
 # [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0],
 # [0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0],
 # [0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1]]




    # 随机生成
    # start_time = time.time()
    # n = 750
    # matrix = generate_symmetric_matrix1(n,0.9)


    #################真实数据################
    # 打开文件并读取数据
    txtname = "E:\学习\研一\概念蒸馏\pythonProject1\data_set\ca-CSphd.txt"
    print(txtname)
    with open(txtname, 'r',encoding='utf-8') as file:
        # 逐行读取数据
        lines = file.readlines()
    # ################# 已经是矩阵 ##################
    # # 初始化二维列表
    # n = len(lines)
    # matrix = []
    #
    # # 遍历每一行数据（已经是矩阵）
    # for line in lines:
    #     # 将每一行的数字分割并转换为整数，然后存储到一维列表中
    #     row = [int(num) for num in line.split()]
    #
    #     # 将一维列表添加到二维列表中
    #     matrix.append(row)
    ################## 已经是矩阵 ##################
    ###############（第一列是行，第二列是列）############
    # 遍历每一行数据（第一列是行，第二列是列）
    # 获取文件中行数，并将其用于初始化矩阵
    n = 1882
    matrix = [[1 if i == j else 0 for i in range(n)] for j in range(n)]
    for line in lines:
        # 将每一行的数字分割并转换为整数
        row, col = map(int, line.split())
        # print(row,col)

        # 根据data.txt中的信息将相应位置的元素设置为1
        matrix[row - 1][ col - 1] = 1
        matrix[col - 1][row - 1] = 1
    ###############（第一列是行，第二列是列）############
    #
    # count_ones = sum(row.count(1) for row in matrix)
    # print("1的总个数为：", count_ones)
    # num_1 = (count_ones - n) / 2
    # print("1的个数为：", num_1)
    # print(matrix)
    ####################### 动态 ##########################
    intersections_0 = []
    intersections_1 = []
    intersections_2 = []
    intersections_3 = []
    intersections_a = []
    intersections_b = []
    intersections_c = []
    intersections_d = []
    d_time = []
    p_time = []


    for i in range(2, len(matrix) + 1):
        new_row = ''.join(map(str, matrix[i - 1][:i]))
        row_num = i - 1
        # print("new_row",new_row)
        # print("row_num",row_num)
        # print("intersections_0",intersections_0)
        # intersections_0 = dynamic_add(intersections_0, row_num, new_row)
        # print("intersections_0",intersections_0)
        # intersections_1 = dynamic_add_1(intersections_1, row_num, new_row)
        # intersections_2 = dynamic_add_2(intersections_2, row_num, new_row)
        start_time = time.time()
        intersections_3 = dynamic_add_3(intersections_3, row_num, new_row)
        end_time = time.time()
        d_time.append(end_time - start_time)
        # print("intersections_2", intersections_2)
        # intersections_a = dynamic_add1(intersections_a, row_num, new_row)
        # # intersections_b = dynamic_add2(intersections_b, row_num, new_row)
        # start_time = time.time()
        # intersections_c = dynamic_add3(intersections_c, row_num, new_row)
        # end_time = time.time()
        # p_time.append(end_time - start_time)
        # intersections_d = dynamic_add4(intersections_d, row_num, new_row)
        # print(intersections_c)
        # intersections_d = dynamic_add4(intersections_d, row_num, new_row)
        # print(intersections_c)
        # print("intersections_c",intersections_0)

    # total_length = 0
    # # print("intersections_0",intersections_0)
    # for item in intersections_0:
    #     total_length += len(item)
    #     print(item)
    # print("动态_等势概念1.0: ", len(intersections_0), total_length)
    # num = recover(matrix, intersections_0)
    # if num:
    #     print("冗余度：  ", 1 - (num_1 / num))
    #     print("对象关联度： ", num_1 / total_length)
    #
    # total_length = 0
    # # print("intersections_1",intersections_1)
    # for item in intersections_1:
    #     total_length += len(item)
    #     print(item)
    # print("动态_等势概念2.0: ", len(intersections_1), total_length)
    # num = recover(matrix, intersections_1)
    # if num:
    #     print("冗余度：  ", 1 - (num_1 / num))
    #     print("对象关联度： ", num_1 / total_length)
    #
    # total_length = 0
    # # print("intersections_2", intersections_2)
    # for item in intersections_2:
    #     total_length += len(item)
    #     # print(item)
    # print("动态_等势概念3.0: ", len(intersections_2), total_length)
    # num = recover(matrix, intersections_2)
    # if num:
    #     print("冗余度：  ", 1 - (num_1 / num))
    #     print("对象关联度： ", num_1 / total_length)
    #
    total_length = 0
    print("intersections_3", intersections_3)
    print(len(intersections_3))
    # 转换为目标格式的字符串
    formatted_result = '[' + ', '.join(['{' + ', '.join(map(str, sub_set)) + '}' for sub_set in intersections_3]) + ']'

    # 打开文件准备写入
    # with open('750.txt', 'w') as file:
    #     file.write(formatted_result)
    #
    # print("结果已成功按指定格式写入 output.txt 文件。")
    # for item in intersections_3:
    #     total_length += len(item)
    #     # print(item)
    print("动态_等势概念3.0: ", len(intersections_3), total_length)
    num = recover(matrix, intersections_3)
    if num:
        # print("冗余度：  ", 1 - (num_1 / num))
        # print("对象关联度： ", num_1 / total_length)
        print(f"运行时间: {sum(d_time):4f}")

    # total_length = 0
    # # print("intersections_a", intersections_a)
    # for item in intersections_a:
    #     total_length += len(item)
    #     # print(item)
    # print("动态_伪等势概念1.0: ", len(intersections_a), total_length)
    # num = recover(matrix, intersections_a)
    # if num:
    #     print("冗余度：  ", 1 - (num_1 / num))
    #     print("对象关联度： ", num_1 / total_length)
    #
    # total_length = 0
    # # print("intersections_b", intersections_b)
    # for item in intersections_b:
    #     total_length += len(item)
    #     # print(item)
    # print("动态_伪等势概念2.0: ", len(intersections_b), total_length)
    # num = recover(matrix, intersections_b)
    # if num:
    #     print("冗余度：  ", 1 - (num_1 / num))
    #     print("对象关联度： ", num_1 / total_length)

    # total_length = 0
    # print("intersections_c", intersections_c)
    # for item in intersections_c:
    #     total_length += len(item)
    #     # print(item)
    # print("动态_伪等势概念3.0: ", len(intersections_c), total_length)
    # num = recover(matrix, intersections_c)
    # if num:
    #     print("冗余度：  ", 1 - (num_1 / num))
    #     print("对象关联度： ", num_1 / total_length)
    #     print(f"运行时间: {sum(p_time):4f}")
    # total_length = 0
    # # print("intersections_c", intersections_c)
    # for item in intersections_d:
    #     total_length += len(item)
    #     # print(item)
    # print("动态_伪等势概念4.0: ", len(intersections_d), total_length)
    # num = recover(matrix, intersections_d)
    # if num:
    #     print("冗余度：  ", 1 - (num_1 / num))
    #     print("对象关联度： ", num_1 / total_length)

    # total_length = 0
    # # print("intersections_0",intersections_0)
    # result = static(intersections_0)
    # print(matrix,result)
    # intersections_min = find_smallest_matrix_list(matrix, result)
    # for item in intersections_min:
    #     total_length += len(item)
    #     # print(item)
    # print("静态_最小等势概念1.0: ", len(intersections_min), total_length)
    # recover(matrix, intersections_min)

    #######################静态##########################
    # result = []
    # for row in matrix:
    #     ones_indices = {index + 1 for index, value in enumerate(row) if value == 1}
    #     result.append(ones_indices)
    # intersections = find_set_intersections2(result)
    # print(len(intersections))
    # total_length = 0
    # for item in intersections:
    #     # print(item)
    #     total_length += len(item)
    # print("静态1.0: ",len(intersections), total_length)


