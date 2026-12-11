# 本地 Adobe Illustrator 深度学习与医学图像论文绘图技能 · `medical-dl-illustrator-figure`

直接驱动本机桌面版 **Adobe Illustrator**（通过 Python + Windows COM + ExtendScript `.jsx`），自动设计、生成并逐像素视觉审计达到顶刊出版标准的 **深度学习 / 医学图像分析 / 视觉语言模型 / 遥感模型框架图** 与 **多面板定量实验图**，一次导出 **100% 原生分层可编辑 `.ai` 原稿 + 矢量 `.pdf` + 高清 `.png` 预览**。

彻底告别“满屏矩形文字框堆砌的 AI 流程图感”：以 **双阶段分区（`Stage I / Stage II`）**、**🔥可学习 / ❄️冻结矢量徽章**、**梯形包络 + 3D 等轴特征金字塔**、**虚线放大投影锥内嵌子电路**、**`⊕ / ⊗ / ©` 纯矢量算子节点**、**真实多模态切片 3D 立方体与矩阵热力图**、**内联阈值密度分布小图** 及 **底部统一图例栏** 构建零废话视觉叙事。

---

## 核心特性

- **100% 原生可编辑 `.ai` 文档**：所有图形按 `00_Canvas` $\to$ `05_Text` 语义分层并编组（`GroupItem`），全部公式与标签均为原生可编辑 `TextFrame`（采用单文本框字符级 `baselineShift` 真上下标，绝不拆碎公式，也绝非位图套壳）。
- **跨 WindowStation 自愈 COM 桥接守护进程**：内置 `scripts/ai_com_daemon.py` 与 `scripts/ai_submit.py`，解决 Agent 沙箱非交互式 WindowStation 与桌面 `Illustrator.exe` 单例互斥锁（`0x80080005` / `MK_E_UNAVAILABLE`）冲突，单张多面板矢量图平均渲染耗时 `2.5–6.5 s`。
- **双模式架构制图（纯矢量顶会风 + Nano Banana 局部 3D 立体资产混合风）**：
  - **纯矢量模式**：完全由 ExtendScript 代码绘制梯形、3D 等轴特征金字塔与算子电路（适合严禁 AI 图像元素的期刊）。
  - **混合立体模式（Hybrid 3D）**：调用生图模型仅生成 **2–3 个零文字局部 3D 科研组件**（如 3D 半透明器官体素体、量子布洛赫球晶格、3D 光学分束棱镜），经 `scripts/clean_3d_icon_asset.py` 四连通边界抗锯齿去底并匹配卡片底色后无边框嵌入 Illustrator，同时保留 **100% 真实实验切片、精确数值矩阵与原生可编辑矢量公式**。
- **真实科研数据与医学切片驱动**：内置 `scripts/clean_radiology_crop.py`（基于图像边界四连通 BFS 将 MRI/CT 外部灰底安全转换为 `#0D131F` 深色放射学方形图版，绝不改动脑组织内部像素）。
- **强制闭环视觉审计（Stage-5 Visual Critic）**：每次导出高清 `.png` 后自动逐像素核查缺字框（`[X]`）、连线穿字、放大锥压字、图例遮挡与表图数值一致性。

---

## 环境依赖

1. **Windows 桌面环境**，已安装 **Adobe Illustrator CC / 2024 / 2025+**。
2. Python 3.9+，安装依赖：

```powershell
pip install -r requirements.txt
```

---

## 安装到任意电脑（Antigravity / Codex / Claude Code）

将本仓库直接克隆到对应 Agent 的全局 `skills` 目录即可自动发现：

### 1. Google Antigravity（推荐全局目录）

```powershell
git clone https://github.com/qihaoxu0/medical-dl-illustrator-figure.git "$env:USERPROFILE\.gemini\config\skills\medical-dl-illustrator-figure"
```

### 2. OpenAI Codex CLI

```powershell
git clone https://github.com/qihaoxu0/medical-dl-illustrator-figure.git "$env:USERPROFILE\.codex\skills\medical-dl-illustrator-figure"
```

### 3. Claude Code

```powershell
git clone https://github.com/qihaoxu0/medical-dl-illustrator-figure.git "$env:USERPROFILE\.claude\skills\medical-dl-illustrator-figure"
```

---

## 调用示例

在 Antigravity / Codex / Claude Code 会话中直接输入：

```text
请使用 medical-dl-illustrator-figure 技能，从当前工程提取真实多模态医学切片和实验统计数据，用本地 Adobe Illustrator 画出论文全部配图（含双阶段模型框架图与定量实验图），输出分层可编辑 .ai、矢量 .pdf 和高清 .png，并逐张做视觉检查。
```

其他常用指令：

- “现在的图一全是文字框、AI 感太重，请用 `medical-dl-illustrator-figure` 按 `Stage I / Stage II` + 🔥/❄️ 徽章 + 虚线放大锥子面板风格在本地 Illustrator 里重画。”
- “用本地 Adobe Illustrator 把消融实验森林图、边界离群点轴位 MRI 解剖图和训练动力学双轴曲线画成投稿级 `.ai + .pdf + .png`。”

---

## 仓库目录结构

- `SKILL.md`：技能触发条件与强制 6 阶段标准工作流（数据提取 $\to$ 视觉语法规划 $\to$ COM 守护进程 $\to$ `AISceneBuilder` 构建 $\to$ 视觉审计闭环 $\to$ 图注同步）。
- `scripts/`
  - `ai_com_daemon.py`：持久化自愈 Windows COM 守护进程（自动重连与单例锁退避重试）。
  - `ai_submit.py`：`.jsx` 渲染任务队列提交工具（支持 CLI 与 Python 导入）。
  - `ai_jsx_lib.py`：`AISceneBuilder` 核心矢量原语库（`cuboid_3d`、`trapezoid`、`flame_icon`、`snowflake_icon`、`op_node`、`block_arrow`、`zoom_cone`、`density_curve`、`placed_image`、`rich_text`、`arrow`、`marker`）。
  - `clean_radiology_crop.py`：放射学切片外部背景深色化与 `1:1` 居中裁剪工具。
  - `clean_3d_icon_asset.py`：无字 3D 局部立体视觉资产四连通抗锯齿去底与 Illustrator 卡片底色无缝融合工具。
- `references/`
  - `visual-grammar-cfipt-ttl-medical.md`：顶刊深度学习与医学图像框架图 8 大构图原语规范。
  - `illustrator-com-pitfalls.md`：Windows COM 隔离会话与 Illustrator ExtendScript 崩溃/缺字避坑铁律。
- `examples/`
  - `build_dual_stage_framework_template.py`：双阶段深度学习框架图最小可运行模板。
