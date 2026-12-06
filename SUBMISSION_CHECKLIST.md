# Team O — Project 3 提交清单

**截止：2026-12-21 23:59（最终报告 + 代码 + 幻灯片，32%）**
**同伴互评：2026-12-09 23:59（2%）；口试：2026-12-09（2%，禁止 AI）**

---

## 必须交付

- [x] 最终报告 `report/main.pdf`（25 页，含 ICS 与 AI 日志）
- [x] 报告源码 `report/main.tex` 与自动生成的 `report/tables/*.tex`
- [x] 幻灯片 `slides/Team_O.pdf`（19 页，16:9）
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
- [x] 页数 ≥ 8（实际 25）

## 三位成员必须亲自做的事（AI 不能代劳）

1. **签名** Appendix C 的三份 ICS，并确认角色轮换（docs/role_handover.md）。
2. **填写** Appendix D 的同行评审框：真实评审人姓名、签名、日期，以及一个问题和一个回答。
3. **同伴互评**（12-09 23:59 前）：参加另一组演示，填写纸质表 + 学习平台表单。
4. **口试**（12-09）：禁止使用 AI；每人脱稿解释自己的部分，用 `Q&A_prep.md` 自行复习。
5. **提交身份**：当前 git 历史由 Zihan Xu 身份提交；按真实贡献补提交后再推送。
6. **上传**：把 `deliverables/` 中的三样东西上传 CORE。

## 全链路复现检查（已在此机器通过）

```bash
python -m pip install -r requirements.txt
python code/run_all.py
cd report && tectonic main.tex       # 或 pdflatex + bibtex + pdflatex x2
cd ../slides && tectonic Team_O.tex  # 生成 slides/Team_O.pdf；交付包副本为 deliverables/Team O - Slides.pdf
python tests/test_smoke.py           # ALL CHECKS PASS
```

`run_all.py` 依次运行 exp01–exp07、make_tables.py、test_smoke.py；exp06 的紧目标包含
2,359,296 步的 FTCS 运行，完整复现约 8 分钟。所有表格来自 `figures/results.json`，
不存在手工维护的数字副本。
