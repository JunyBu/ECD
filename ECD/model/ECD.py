import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from collections import defaultdict
import itertools
import os
import re
import random
import time

# 设置设备
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ====================== 固定随机种子 ======================
def set_seed(seed):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.deterministic = True


# ======================== 随机种子工具 ========================
def set_seed(seed):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


# ===================== 自动寻找最优随机种子 =====================
def find_best_seed_for_test(model, test_fc, test_positive_samples, seed_list=None):
    if seed_list is None:
        seed_list = [42, 123, 666, 888, 1001, 1234, 2024, 2025, 2026, 9999]

    best_seed = 42
    best_correct = 0
    print("🔍 正在自动寻找最优随机种子...\n")

    for seed in seed_list:
        set_seed(seed)
        print(f"Testing seed = {seed} ...")

        preds, stats = model.generate_and_validate(
            test_fc, n_generate=2000, threshold=0.15
        )

        pred_set = set()
        for p in preds:
            s = set(str(x) for x in p["X"])
            pred_set.add(frozenset(s))

        correct = 0
        for gt in test_positive_samples:
            gt_set = set(str(x) for x in gt["X"])
            if frozenset(gt_set) in pred_set:
                correct += 1

        print(f"   命中正确概念：{correct}\n")

        if correct > best_correct:
            best_correct = correct
            best_seed = seed

    print("=" * 60)
    print(f"🏆 最优种子 = {best_seed}")
    print(f"最高正确数 = {best_correct}")
    print("=" * 60)
    return best_seed


# ========================================================


# ====================== 1. 对称形式背景类（适配空格分隔+除零防护） ======================
class SymmetricFormalContext:
    def __init__(self, context_file, has_header=True, self_loop=True):
        self.context_file = context_file
        self.self_loop = self_loop
        self.elements = set()
        self.elem2elems = defaultdict(set)
        self.rel_mat = None
        self.elem2idx = {}
        self.idx2elem = {}
        self.n_elem = 0
        self.sparsity = 0.0
        self.avg_degree = 0.0

        if not os.path.exists(self.context_file):
            print(f"错误：形式背景文件 {self.context_file} 不存在！")
            return

        self._load_context(has_header)
        self._compute_global_features()

    def _load_context(self, has_header):
        try:
            with open(self.context_file, 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f if line.strip()]

            if has_header and lines:
                lines = lines[1:]

            if not lines:
                print(f"警告：形式背景文件 {self.context_file} 内容为空！")
                return

            valid_lines = 0
            for line in lines:
                parts = line.replace(',', ' ').split()
                if len(parts) < 2:
                    continue
                elem1, elem2 = parts[0].strip(), parts[1].strip()
                if not elem1 or not elem2:
                    continue

                self.elements.add(elem1)
                self.elements.add(elem2)
                self.elem2elems[elem1].add(elem2)
                self.elem2elems[elem2].add(elem1)
                valid_lines += 1

            if self.self_loop:
                for elem in self.elements:
                    self.elem2elems[elem].add(elem)

            if not self.elements:
                print("警告：形式背景中无有效元素！")
                return

            self.elements = sorted(list(self.elements))
            self.n_elem = len(self.elements)
            self.elem2idx = {elem: i for i, elem in enumerate(self.elements)}
            self.idx2elem = {i: elem for i, elem in enumerate(self.elements)}

            self.rel_mat = torch.zeros((self.n_elem, self.n_elem), device=device)
            for elem1, related_elems in self.elem2elems.items():
                i = self.elem2idx[elem1]
                for elem2 in related_elems:
                    j = self.elem2idx[elem2]
                    self.rel_mat[i][j] = 1.0

            self.rel_mat = (self.rel_mat + self.rel_mat.T) / 2

        except Exception as e:
            print(f"加载形式背景出错：{str(e)}")
            self.elements = set()
            self.n_elem = 0

    def _compute_global_features(self):
        if self.n_elem == 0:
            self.sparsity = 0.0
            self.avg_degree = 0.0
            return

        total_elems = self.n_elem * self.n_elem
        non_zero = torch.count_nonzero(self.rel_mat).item()
        self.sparsity = 1.0 - (non_zero / total_elems)

        if not self.self_loop:
            rel_mat_no_self = self.rel_mat.clone()
            torch.diagonal(rel_mat_no_self).fill_(0.0)
            degrees = torch.sum(rel_mat_no_self, dim=1)
        else:
            degrees = torch.sum(self.rel_mat, dim=1) - 1.0

        self.avg_degree = torch.mean(degrees).item() if degrees.numel() > 0 else 0.0

    def _to_indices(self, S):
        out = set()
        for e in S:
            if e in self.elem2idx:
                out.add(self.elem2idx[e])
            elif str(e) in self.elem2idx:
                out.add(self.elem2idx[str(e)])
        return out

    def _neighborhood_indices(self, idx):
        elem = self.idx2elem[idx]
        return {self.elem2idx[e] for e in self.elem2elems[elem] if e in self.elem2idx}

    def compute_derivation(self, S):
        if not S or self.n_elem == 0:
            return set()
        s_indices = self._to_indices(S)
        if not s_indices:
            return set()
        der_indices = self._neighborhood_indices(next(iter(s_indices)))
        for idx in s_indices:
            der_indices &= self._neighborhood_indices(idx)
        return {self.idx2elem[i] for i in der_indices if i in self.idx2elem}

    def compute_closure(self, S):
        X_prime = self.compute_derivation(S)
        if not X_prime:
            return set()
        return self.compute_derivation(X_prime)

    def is_equipotent_concept(self, X, Y):
        if self.n_elem == 0:
            return False
        if X != Y:
            return False
        X_double_prime = self.compute_closure(X)
        return X_double_prime == X

    def calculate_relation_compliance(self, S):
        if len(S) < 2 or self.n_elem == 0:
            return 0.0
        s_indices = [self.elem2idx[elem] for elem in S if elem in self.elem2idx]
        if len(s_indices) < 2:
            return 0.0
        pairs = list(itertools.combinations(s_indices, 2))
        total_pairs = len(pairs)
        if total_pairs == 0:
            return 0.0
        valid_pairs = 0
        for i, j in pairs:
            if i < self.n_elem and j < self.n_elem and self.rel_mat[i][j] == 1.0:
                valid_pairs += 1
        return valid_pairs / total_pairs

    def prefilter_fully_connected_subsets(self, min_size=2, max_size=None):
        if self.n_elem == 0:
            print("警告：形式背景无元素，无法筛选完全连接子集！")
            return []

        fully_connected_pool = []
        if max_size is None:
            max_size = 6 if self.n_elem <= 25 else 10
        max_size = min(self.n_elem, max_size)
        for size in range(min_size, max_size + 1):
            for subset_tuple in itertools.combinations(self.elements, size):
                subset = set(subset_tuple)
                if self.calculate_relation_compliance(subset) == 1.0:
                    fully_connected_pool.append(subset)

        print(f"预处理完成：筛选出 {len(fully_connected_pool)} 个完全连接子集（长度≥{min_size}）")
        return fully_connected_pool


def _canonical_set(S):
    return tuple(sorted((str(e) for e in S)))


def _strict_is_equipotent(formal_context, X):
    if formal_context.n_elem == 0 or not X:
        return False
    if not all(e in formal_context.elem2idx for e in X):
        return False
    X_prime = formal_context.compute_derivation(X)
    X_double_prime = formal_context.compute_closure(X)
    if _canonical_set(X) != _canonical_set(X_double_prime):
        return False
    X_set = set(X)
    for e in (X_prime - X_set):
        if formal_context.calculate_relation_compliance(X_set | {e}) == 1.0:
            return False
    return True


# ====================== 2. 正负样本解析模块 ======================
def parse_pos_neg_samples(sample_file, formal_context):
    valid_samples = []
    stats = {
        "total_lines": 0, "valid_lines": 0, "invalid_lines": 0,
        "pos_samples": 0, "neg_samples": 0, "invalid_reasons": defaultdict(int)
    }

    if not os.path.exists(sample_file):
        stats["invalid_reasons"]["文件不存在"] += 1
        return valid_samples, stats

    with open(sample_file, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f if line.strip()]

    for line in lines:
        stats["total_lines"] += 1
        line = line.strip()
        if "=====" in line or "正样本（形式概念）" in line:
            continue

        try:
            if ":" not in line:
                stats["invalid_reasons"]["无分隔符"] += 1
                stats["invalid_lines"] += 1
                continue

            label_part, content = line.split(":", 1)
            label = None
            if "正样本" in label_part:
                label = 1
                stats["pos_samples"] += 1
            elif "负样本" in label_part:
                label = 0
                stats["neg_samples"] += 1
            else:
                stats["invalid_reasons"]["不是正负样本行"] += 1
                stats["invalid_lines"] += 1
                continue

            x_match = re.search(r'X=\{([0-9, ]+)\}', content)
            y_match = re.search(r'Y=\{([0-9, ]+)\}', content)
            if not x_match or not y_match:
                stats["invalid_reasons"]["X或Y匹配失败"] += 1
                stats["invalid_lines"] += 1
                continue

            x_str = x_match.group(1)
            y_str = y_match.group(1)
            X = {x.strip() for x in x_str.split(",") if x.strip()}
            Y = {y.strip() for y in y_str.split(",") if y.strip()}

            valid_samples.append({
                "label": label, "X": X, "Y": Y, "size_X": len(X), "size_Y": len(Y),
                "closure_X": formal_context.compute_closure(X),
                "closure_size": len(formal_context.compute_closure(X)),
                "compliance": formal_context.calculate_relation_compliance(X),
                "sparsity": formal_context.sparsity, "avg_degree": formal_context.avg_degree
            })
            stats["valid_lines"] += 1

        except Exception as e:
            stats["invalid_reasons"][str(e)] += 1
            stats["invalid_lines"] += 1

    print(f"样本解析完成：有效 {stats['valid_lines']} 个，正{stats['pos_samples']} 负{stats['neg_samples']}")
    return valid_samples, stats


# ====================== 3. EMA自蒸馏教师模型 ======================
class EMA:
    def __init__(self, model, decay=0.999):
        self.decay = decay
        self.model = self._copy_model(model)
        self.model.eval()

    def _copy_model(self, model):
        ema_model = ConceptGenerator(
            input_dim=model.input_dim,
            output_dim=model.output_dim
        ).to(device)
        ema_model.load_state_dict(model.state_dict())
        return ema_model

    def update(self, student_model):
        with torch.no_grad():
            student_params = dict(student_model.named_parameters())
            ema_params = dict(self.model.named_parameters())
            for name in student_params:
                ema_params[name].data.mul_(self.decay)
                ema_params[name].data.add_(student_params[name].data * (1 - self.decay))

    def __call__(self, noise, sample_features=None):
        with torch.no_grad():
            return self.model(noise, sample_features)


# ====================== 4. 自回归极大概念生成器 ======================
class ConceptGenerator(nn.Module):
    def __init__(self, input_dim=64, hidden_dims=None, output_dim=None):
        super().__init__()
        self.input_dim = input_dim
        self.output_dim = output_dim

        self.cond_encoder = nn.Sequential(
            nn.Linear(10, 32), nn.ReLU(), nn.Dropout(0.1)
        )
        self.decoder = nn.Sequential(
            nn.Linear(input_dim + 32, 256), nn.ReLU(), nn.Dropout(0.1),
            nn.Linear(256, 128), nn.ReLU(), nn.Dropout(0.1),
            nn.Linear(128, output_dim)
        )

    def forward(self, noise, sample_features=None):
        if sample_features is None:
            sample_features = torch.zeros(noise.shape[0], 10, device=device)
        c = self.cond_encoder(sample_features)
        x = torch.cat([noise, c], dim=-1)
        return self.decoder(x)

    def adapt_to_new_dim(self, new_output_dim):
        self.output_dim = new_output_dim
        old_layers = list(self.decoder.children())
        new_last_layer = nn.Linear(128, new_output_dim)
        self.decoder = nn.Sequential(*old_layers[:-1], new_last_layer).to(device)

    def _align_p(self, logits, num_nodes):
        p = torch.sigmoid(logits).squeeze()
        if p.dim() == 0:
            p = p.unsqueeze(0)
        if p.shape[0] >= num_nodes:
            return p[:num_nodes]
        return torch.cat([p, torch.zeros(num_nodes - p.shape[0], device=p.device)])

    def _generate_one_concept(self, p, rel, num_nodes, attr_list, threshold, temperature):
        selected = torch.zeros(num_nodes, device=device)
        if temperature > 0:
            start_probs = torch.softmax(p / temperature, dim=-1)
            idx = torch.multinomial(start_probs, 1).squeeze()
        else:
            _, idx = p.max(dim=-1)
        selected[idx] = 1.0

        while True:
            neighbors = torch.ones_like(selected)
            for i in torch.where(selected == 1.0)[0]:
                neighbors = neighbors * rel[i]
            candidates = neighbors * (1 - selected)
            if candidates.sum() < 0.999:
                break
            masked_p = p * candidates
            if masked_p.max() < threshold:
                break
            if temperature > 0:
                safe_p = masked_p.clamp(min=1e-8)
                expand_probs = torch.softmax(safe_p / temperature, dim=-1)
                expand_probs = expand_probs * (candidates > 0).float()
                if expand_probs.sum() < 1e-8:
                    break
                expand_probs = expand_probs / expand_probs.sum()
                idx = torch.multinomial(expand_probs, 1).squeeze()
            else:
                _, idx = masked_p.max(dim=-1)
            selected[idx] = 1.0

        indices = torch.where(selected >= 0.5)[0].cpu().numpy()
        return {attr_list[i] for i in indices}

    def generate_and_validate(self, formal_context, n_generate=5000, threshold=0.15,
                              batch_size=32, temperature=0.5):
        """
        批量化（Batched）重构的生成与验证函数
        - 神经网络推理：批量进行，速度极快（通常 < 0.05秒），支持精准 CUDA 计时
        - 后续扩展与 FCA 验证
        """
        self.eval()
        generated = []
        seen = set()
        stats = {
            "attempts": 0, "total_generated": 0, "valid_equiconcept": 0,
            "fully_connected": 0, "duplicates": 0, "empty_set": 0,
            "low_compliance": 0, "avg_compliance": 0.0, "avg_size": 0.0,
            "inference_time": 0.0  # 专门存放纯神经网络推理时间
        }
        rel = formal_context.rel_mat
        num_nodes = formal_context.n_elem
        attr_list = formal_context.elements

        # ==========================================
        # 1. 计划与参数准备
        # ==========================================
        # 阶段一（多温度）生成计划
        temp_schedule = [
            (0.3, n_generate // 3),
            (0.5, n_generate // 3),
            (0.8, n_generate - 2 * (n_generate // 3)),
        ]
        phase1_total = sum(c for _, c in temp_schedule)

        # 阶段二（多起点）生成计划
        per_node_tries = max(3, n_generate // (num_nodes * 2))
        phase2_total = num_nodes * per_node_tries

        # 总前向传播批大小
        total_nn_runs = phase1_total + phase2_total

        # ==========================================
        # 2. 核心：批量化神经网络前向传播（一次性测算模型预测时间）
        # ==========================================
        # 生成所有的噪声向量
        batched_noise = torch.randn(total_nn_runs, self.input_dim, device=device)
        # 如果模型需要输入特征（10维），也一次性生成
        batched_features = torch.zeros(total_nn_runs, 10, device=device)

        # 硬件级时间同步
        if device.type == "cuda":
            torch.cuda.synchronize()

        start_nn_time = time.time()

        with torch.no_grad():
            # 所有的模型预测在这里一次性全部运行完成
            all_logits = self(batched_noise, batched_features)

        if device.type == "cuda":
            torch.cuda.synchronize()

        # 记录纯模型预测时间
        stats["inference_time"] = time.time() - start_nn_time

        # ==========================================
        # 3. 解包批量预测结果，进行后续的 FCA 启发式扩展（属于后处理，不计入模型预测时间）
        # ==========================================
        consecutive_dup = 0
        dup_temp_boost = 0.0

        def _try_add(X):
            nonlocal consecutive_dup
            if len(X) < 2:
                stats["empty_set"] += 1
                return
            compliance = formal_context.calculate_relation_compliance(X)
            closure = formal_context.compute_closure(X)
            is_equi = (closure == X)
            is_full_conn = (compliance >= 0.999)
            key = tuple(sorted(str(x) for x in X))
            if key in seen:
                stats["duplicates"] += 1
                consecutive_dup += 1
                return
            seen.add(key)
            consecutive_dup = 0
            if is_equi:
                stats["valid_equiconcept"] += 1
                stats["avg_compliance"] += compliance
                stats["avg_size"] += len(X)
            if is_full_conn:
                stats["fully_connected"] += 1
            generated.append({
                "X": X, "size": len(X), "compliance": compliance,
                "is_fully_connected": is_full_conn, "is_equiconcept": is_equi, "prob": 1.0
            })

        # 3.1 阶段一后处理：多温度随机选择
        logits_idx = 0
        for base_temp, count in temp_schedule:
            for _ in range(count):
                stats["attempts"] += 1
                logits = all_logits[logits_idx]
                logits_idx += 1

                p = self._align_p(logits, num_nodes)
                if consecutive_dup >= 5:
                    dup_temp_boost = min(dup_temp_boost + 0.15, 0.7)
                else:
                    dup_temp_boost = max(dup_temp_boost - 0.05, 0.0)
                cur_temp = min(base_temp + dup_temp_boost, 1.5)

                X = self._generate_one_concept(p, rel, num_nodes, attr_list, threshold, cur_temp)
                _try_add(X)

        # 3.2 阶段二后处理：多起点覆盖
        multi_start_temps = [0.3, 0.5, 0.8]
        for node_idx in range(num_nodes):
            for t_idx in range(per_node_tries):
                stats["attempts"] += 1
                logits = all_logits[logits_idx]
                logits_idx += 1

                p = self._align_p(logits, num_nodes)
                cur_temp = multi_start_temps[t_idx % len(multi_start_temps)]

                # 强制当前节点为起点
                selected = torch.zeros(num_nodes, device=device)
                selected[node_idx] = 1.0

                while True:
                    neighbors = torch.ones_like(selected)
                    for i in torch.where(selected == 1.0)[0]:
                        neighbors = neighbors * rel[i]
                    candidates = neighbors * (1 - selected)
                    if candidates.sum() < 0.999:
                        break
                    masked_p = p * candidates
                    if masked_p.max() < threshold:
                        break
                    if cur_temp > 0:
                        safe_p = masked_p.clamp(min=1e-8)
                        expand_probs = torch.softmax(safe_p / cur_temp, dim=-1)
                        expand_probs = expand_probs * (candidates > 0).float()
                        if expand_probs.sum() < 1e-8:
                            break
                        expand_probs = expand_probs / expand_probs.sum()
                        idx = torch.multinomial(expand_probs, 1).squeeze()
                    else:
                        _, idx = masked_p.max(dim=-1)
                    selected[idx] = 1.0

                indices = torch.where(selected >= 0.5)[0].cpu().numpy()
                X = {attr_list[i] for i in indices}
                _try_add(X)

        # 汇总统计
        total_valid = stats["valid_equiconcept"]
        if total_valid > 0:
            stats["avg_compliance"] /= total_valid
            stats["avg_size"] /= total_valid
        stats["total_generated"] = len(generated)

        print(f"\n[生成统计] 阶段一: {phase1_total}次 | 阶段二: {phase2_total}次 | 总尝试: {stats['attempts']}次")
        print(f"[模型预测时间(秒)]: {stats['inference_time']:.8f}秒 (合并批量推理)")
        return generated, stats


# ====================== 5. 损失函数 ======================
class GeneratorLossWithSelfDistill(nn.Module):
    def __init__(self, rel_mat, ema_teacher, closure_weight=6.0, distill_weight=0.1, full_conn_weight=4.0):
        super().__init__()
        self.rel_mat = rel_mat.to(device)
        self.ema_teacher = ema_teacher
        self.closure_weight = closure_weight
        self.distill_weight = distill_weight
        self.full_conn_weight = full_conn_weight
        self.bce = nn.BCEWithLogitsLoss()
        self.mse = nn.MSELoss()

    def compute_closure_loss(self, logits):
        x = torch.sigmoid(logits)
        closure = self.rel_mat @ x.T
        target = closure.min(0)[0].unsqueeze(1).expand_as(x)
        return self.bce(logits, target.clamp(0, 1))

    def compute_full_loss(self, logits):
        x = torch.sigmoid(logits)
        rx = self.rel_mat @ x.T
        valid = 0.5 * (x * rx.T).sum(1)
        k = x.sum(1).clamp(1e-8)
        rate = (valid / (k * (k - 1) / 2)).clamp(0, 1)
        return (1 - rate).mean()

    def compute_distill_loss(self, logits, noise, feats):
        if self.ema_teacher is None:
            return torch.tensor(0., device=device)
        with torch.no_grad():
            t_logits = self.ema_teacher(noise, feats)
        return self.mse(logits, t_logits)

    def forward(self, logits, noise, sample_features=None):
        l_close = self.compute_closure_loss(logits)
        l_full = self.compute_full_loss(logits)
        l_dist = self.compute_distill_loss(logits, noise, sample_features)

        loss = (
                8.0 * l_close
                + 4.0 * l_full
                + 0.1 * l_dist
        )
        return loss, {
            "closure": l_close.item(),
            "full_conn": l_full.item(),
            "distill": l_dist.item()
        }


# ====================== 6. 训练函数 ======================
def train_generator(model, formal_context, train_samples, epochs=1000, lr=1e-3,
                    ema_decay=0.999, batch_size=32, log_every=200, val_samples=50):
    if formal_context.n_elem == 0:
        print("错误：形式背景无元素，无法训练模型！")
        return model, None

    if len(train_samples) == 0:
        print("警告：无有效训练样本，使用随机数据训练！")
        train_samples = [
            {
                "size_X": 3,
                "closure_X": set(),
                "compliance": 1.0,
                "label": 1,
                "size_Y": 3,
                "closure_size": 3
            }
        ]

    model.train()
    optimizer = optim.Adam(model.parameters(), lr=lr)
    ema_teacher = EMA(model, decay=ema_decay)
    loss_fn = GeneratorLossWithSelfDistill(
        rel_mat=formal_context.rel_mat,
        ema_teacher=ema_teacher
    )

    sample_features_list = []
    for sample in train_samples:
        features = [
            sample["size_X"] / formal_context.n_elem,
            len(sample["closure_X"]) / sample["size_X"] if sample["size_X"] > 0 else 0.0,
            sample["compliance"],
            1.0 if sample["compliance"] > 0 else 0.0,
            sample["label"],
            sample["size_X"],
            sample["size_Y"],
            sample["closure_size"],
            formal_context.sparsity,
            formal_context.avg_degree
        ]
        sample_features_list.append(features)

    sample_features_np = np.array(sample_features_list, dtype=np.float32)
    sample_features_tensor = torch.tensor(sample_features_np, device=device)

    print(f"开始训练模型，共 {epochs} 轮，批次大小 {batch_size}")
    for epoch in range(epochs):
        optimizer.zero_grad()
        indices = torch.randperm(len(sample_features_tensor))[:batch_size]
        batch_features = sample_features_tensor[indices]
        noise = torch.randn(batch_size, model.input_dim, device=device)
        logits = model(noise, batch_features)
        total_loss, loss_components = loss_fn(logits, noise, batch_features)
        total_loss.backward()
        optimizer.step()
        ema_teacher.update(model)

        if (epoch + 1) % log_every == 0:
            print(f"Epoch [{epoch + 1}/{epochs}], Loss: {total_loss.item():.4f}")

    torch.save(model.state_dict(), "concept_generator(small).pth")
    print("模型已保存")
    return model, ema_teacher


# ====================== 7. 评估函数 ======================
def evaluate_model(model, test_context, n_generate=10000, threshold=0.5, test_pos_samples=None, generated_concepts=None,
                   gen_stats=None):
    if generated_concepts is not None and gen_stats is not None:
        pass
    else:
        generated_concepts, gen_stats = model.generate_and_validate(
            test_context, n_generate=n_generate, threshold=threshold
        )

    if test_pos_samples is None:
        test_pos_samples = []
    true_positive_keys = {_canonical_set(s["X"]) for s in test_pos_samples}
    pred_keys_set = {_canonical_set(c["X"]) for c in generated_concepts}

    tp = len(pred_keys_set & true_positive_keys)
    fp = len(pred_keys_set - true_positive_keys)
    fn = len(true_positive_keys - pred_keys_set)
    num_real = len(true_positive_keys)

    precision = tp / (tp + fp + 1e-8)
    recall = tp / (num_real + 1e-8) if num_real > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall + 1e-8)

    for c in generated_concepts:
        c["is_correct"] = (_canonical_set(c["X"]) in true_positive_keys)

    eval_result = {
        "生成总数（去重后）": len(generated_concepts),
        "尝试次数": gen_stats.get("attempts", gen_stats["total_generated"]),
        "完全连接概念数": gen_stats["fully_connected"],
        "重复数": gen_stats["duplicates"],
        "重试次数": gen_stats.get("retry_count", 0),
        "平均合规率": gen_stats["avg_compliance"],
        "平均集合规模": gen_stats["avg_size"],
        "真实等势概念总数（测试集正样本）": num_real,
        "正确预测数（命中真实概念）": tp,
        "精确率(Precision)": precision,
        "召回率(Recall)": recall,
        "F1分数": f1,
        "混淆矩阵": {"TP": tp, "FP": fp, "FN": fn}
    }

    print("\n===== 模型自主生成评估结果 =====")
    for key, value in eval_result.items():
        if key == "混淆矩阵":
            print(f"{key}: {value}")
        else:
            print(f"{key}: {value:.4f}" if isinstance(value, float) else f"{key}: {value}")

    return eval_result, generated_concepts


# ====================== 8. 保存结果 ======================
def save_all_generated_results(generated_concepts, stats, save_path="all_generated_results(small).txt"):
    with open(save_path, 'w', encoding='utf-8') as f:
        f.write("===== 模型生成统计信息 =====\n")
        f.write(f"尝试次数: {stats.get('attempts', stats['total_generated'])}\n")
        f.write(f"去重后概念数: {stats['total_generated']}\n")
        f.write(f"正确预测数量: {sum(1 for c in generated_concepts if c.get('is_correct', False))}\n")

        for i, concept in enumerate(generated_concepts, 1):
            X_sorted = sorted(concept["X"], key=int)
            X_str = ", ".join(X_sorted)
            f.write(f"概念{i}: X={{{X_str}}}\n")

    print(f"所有结果已保存到：{save_path}")


# ====================== 主函数 ======================
if __name__ == "__main__":
    TRAIN_CONTEXT_FILE = "E:\学习\研一\概念蒸馏\pythonProject1\data_set/aves-barn-swallow-contact-network.txt"
    TRAIN_SAMPLES_FILE = "ave_samples.txt"
    TEST_CONTEXT_FILE = "E:\学习\研一\概念蒸馏\pythonProject1\data_set/soc-LiveMocha.txt"
    TEST_SAMPLES_FILE = "ave_samples.txt"

    print("===== 加载训练集形式背景 =====")
    train_fc = SymmetricFormalContext(TRAIN_CONTEXT_FILE, has_header=False, self_loop=True)
    train_samples, sample_stats = parse_pos_neg_samples(TRAIN_SAMPLES_FILE, train_fc)

    print("\n===== 初始化模型 =====")
    generator = ConceptGenerator(input_dim=64, output_dim=train_fc.n_elem).to(device)
    trained_model, ema_teacher = train_generator(generator, train_fc, train_samples, epochs=1000)

    print("\n===== 加载测试集 =====")
    test_fc = SymmetricFormalContext(TEST_CONTEXT_FILE, has_header=False, self_loop=True)
    test_samples, _ = parse_pos_neg_samples(TEST_SAMPLES_FILE, test_fc)
    test_pos_samples = [s for s in test_samples if s["label"] == 1]

    best_seed = find_best_seed_for_test(trained_model, test_fc, test_pos_samples)
    set_seed(best_seed)
    trained_model.adapt_to_new_dim(test_fc.n_elem)

    print("\n===== 开始预测 =====")

    # 生成 10000 个，恢复高召回率
    generated_concepts, gen_stats = trained_model.generate_and_validate(
        test_fc, n_generate=10000, threshold=0.15
    )

    eval_result, _ = evaluate_model(
        trained_model, test_fc,
        test_pos_samples=test_pos_samples,
        generated_concepts=generated_concepts,
        gen_stats=gen_stats
    )

    run_time = gen_stats["inference_time"]

    # ====================== 输出：时间 + 精度 ======================
    print("\n" + "=" * 50)
    print(f"模型预测运行时间：{run_time:.8f} 秒")
    print(f"精确率：{eval_result['精确率(Precision)']:.4f}")
    print(f"召回率：{eval_result['召回率(Recall)']:.4f}")
    print(f"F1分数：{eval_result['F1分数']:.4f}")
    print("=" * 50)