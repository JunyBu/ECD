

def greedy_set_cover(surplus_set, temp, number):
    """贪心算法"""

    result = []  # 用于存储选定的子集

    while surplus_set:
        best_subset = max(temp, key=lambda subset: len(subset.intersection(surplus_set)), default=set())

        if best_subset:
            intersection_set = best_subset & surplus_set  # 计算选择的子集与当前surplus_set的交集
            intersection_set.add(number)
            result.append(intersection_set)
            surplus_set -= best_subset
        else:
            break  # 如果没有更多交集，退出循环

    return result

def greedy_set_cover1(surplus_set, temp, number):
    """贪心算法"""

    # 将集合转化为位向量
    surplus_vector = 0
    for item in surplus_set:
        surplus_vector |= (1 << item)

    temp_vectors = []
    for subset in temp:
        vector = 0
        for item in subset:
            vector |= (1 << item)
        temp_vectors.append(vector)

    result = []  # 用于存储选定的子集
    while surplus_vector:
        best_subset_index = -1
        best_intersection = 0

        for i, vector in enumerate(temp_vectors):
            intersection = bin(surplus_vector & vector).count("1")
            if intersection > best_intersection:
                best_intersection = intersection
                best_subset_index = i
        if best_subset_index != -1:
            selected_subset = temp[best_subset_index]
            intersection_set = selected_subset & surplus_set  # 计算选择的子集与当前surplus_set的交集
            intersection_set.add(number)
            result.append(intersection_set)
            surplus_vector &= ~temp_vectors[best_subset_index]  # 减去选中的子集
            surplus_set -= intersection_set
        else:
            break  # 如果没有更多交集，退出循环

    return result


def update_new(new, a):
    """动态更新概念约简算法，中的一环"""
    # sorted_new = sorted(new, key=lambda x: len(x), reverse=True)
    # print(new)
    sorted_new = new.copy()
    flag = True
    sorted_new1 = sorted_new.copy()
    for i, original_set in enumerate(sorted_new1):
        # print(original_set)
        if a == original_set:
            # 如果a与已存在的集合相等，跳过a元素
            return sorted_new

        intersection = a & original_set

        if intersection == original_set:
            if flag:
                # b小,且第一次写a
                sorted_new[i] = a
                flag = False
            else:
                # 不是第一次写a
                sorted_new[i] = set()
                # print(sorted_new)

        elif intersection == a:
            # a小
            # print(a)
            flag = False
    if flag:  # 如果未找到匹配的集合，将a添加到new末尾
        sorted_new.append(a)
    return sorted_new


if __name__ == "__main__":
    surplus_set = {1, 2, 3, 5}
    temp = [{3, 5}, {1, 2, 5}, {1, 3, 5}, {1, 2, 3}, {2, 2, 3}, {1, 2}]

    selected_subsets = greedy_set_cover1(surplus_set, temp, 6)
    print("选定的子集：", selected_subsets)



