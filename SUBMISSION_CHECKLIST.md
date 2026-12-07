# Team O — Project 3 提交清单

**截止：2026-12-21 23:59（最终报告 + 代码 + 幻灯片，32%）**
**同伴互评：2026-12-09 23:59（2%）；口试：2026-12-09（2%，禁止 AI）**

---

## 必须交付

- [x] 最终报告 `report/main.pdf`（29 页，含 ICS 草稿与 AI 日志）
- [x] 报告源码 `report/main.tex` 与自动生成的 `report/tables/*.tex`
- [x] 幻灯片 `slides/Team_O.pdf`（19 页，16:9；1–13 正式 10:00，14 Q&A，15–19 backup）
- [x] 代码（`code/`, `experiments/`, `tests/`）+ `requirements.txt` + 根目录 `run_all.py`
- [x] 七张图 `figures/fig0*.png` + 机器可读结果 `figures/results.json`
- [x] README、Q&A 准备、逐页提示、三人演讲稿
- [x] 交付包 `deliverables/`（报告、代码压缩包、幻灯片）
- [ ] **上传 CORE / 学习平台**（由组长在截止前完成）

## 报告内容核对（简报最小证据链）

- [x] 平滑数据运行（Table tab:smoke, tab:spatial）
- [x] 压力/不连续数据运行（Section 4，tab:clinic, tab:rsweep）
- [x] 分离的空间/时间加密（tab:spatial, tab:tftcs, tab:tcn, tab:pulsecn, tab:pulser）
- [x] 稳定性论证 + 可失败的直接检验（tab:ftcs, tab:sharp, tab:cnbound）
- [x] PDE 专属保真度诊断：一步正性与 Green 函数闭式解（tab:positivity, tab:closedcheck）
- [x] 成本-精度（tab:cost）
- [x] 证伪/失稳实验，代码用 `bypass_guard` 标注（tab:falsification）
- [x] 直接检验无条件估计：CN 范数历史在 $r=0.5,5,50$ 非增（tab:cnbound）
- [x] 问题定义表 + 同行评审框（Appendix D；框内仍需真实同行填写）
- [x] 角色卡与轮换（docs/role_handover.md）
- [x] AI 声明审计四要素 + 4 个挑战提示（Appendix B）
- [x] 三份 ICS（Appendix C，**仍需本人签名**）
- [x] 预计算记录 + 结果并排（Appendix D）
- [x] 一条命令复现：`python code/run_all.py`
- [x] 算法伪代码用 `algorithmic`（Algorithm 1）
- [x] 页数 ≥ 8（实际 29）

## 三位成员必须亲自做的事（AI 不能代劳）

1. **签名** Appendix C 的三份 ICS，并确认角色轮换（docs/role_handover.md）。
2. **填写** Appendix D 的同行评审框：真实评审人姓名、签名、日期，以及一个问题和一个回答。
3. **同伴互评**（12-09 23:59 前）：参加另一组演示，填写纸质表 + 学习平台表单。
4. **口试**（12-09）：禁止使用 AI；每人脱稿解释自己的部分，用 `Q&A_prep.md` 自行复习。
5. **提交身份**：当前 git 历史由 Zihan Xu 身份提交；只能在后续真实工作中补充各自贡献，不得伪造或倒签其他成员的作者历史。
6. **上传**：把 `deliverables/` 中的三样东西上传 CORE。

## 全链路复现检查（已在此机器通过）

```bash
python -m pip install -r requirements.txt
python code/run_all.py
python tests/test_consistency.py     # run_all 末尾也会自动运行
python code/build_deliverables.py    # 编译两遍、打包并逐字节核验交付文件
```

`run_all.py` 先清除旧生成结果，再依次运行 hand checks、exp01–exp07、
`make_tables.py` 和跨文件一致性检查；任何一步失败都会停止，不用旧 JSON 冒充新结果。
exp06 的紧目标包含 2,359,296 步 FTCS 及五次 solve-only 计时，完整复现需数分钟。
所有生成表格来自 `figures/results.json`；正文关键叙述值另由一致性测试抽查，
但不声称 prose 中绝不可能存在未覆盖的人工错误。
