# Soundwave (Transformers: Prime) — Orca & Codex Desktop Pet

> *"Soundwave superior. Autobots inferior."*

一套面向 **Orca Sidekick** 与 **Codex Desktop** 的《变形金刚：领袖之证》**声波（Soundwave · S5 最终版）**手绘作画级机械桌宠素材与全自动确定性构建源码。

内置 **激光鸟（Laserbeak）双目贴胸巡逻 & 歪头停臂 + 霓虹 `:)` 笑脸互动**、**16 姿态纯手绘 3D 桶滚变形（人形 ↔ 无人侦察机 MQ-9 风格隐身载具）**、**手绘金属拉丝机械触手 & TFP 蓝绿太空桥双循环工作态**、**超音速紫色推进尾焰 + 翼尖涡流拖影拖拽飞行**等全套动画，并同时提供 **Orca 360px Retina 高清版** 与 **Codex Desktop / `codex-pets.net` 标准 v2 版（含 360° 声呐面罩追踪与经典台词徽标）**。

---

## 双形态原画预览 / Dual-Form Artwork (S5 Final)

| 人形待机态 (`Robot Mode · 激光鸟贴胸`) | 载具侦察机形态 (`Stealth UAV Drone`) |
| :---: | :---: |
| ![Soundwave Robot](previews/soundwave-robot.png) | ![Soundwave UAV](previews/soundwave-uav.png) |
| 深靛紫蓝金属装甲 + 高肩翼甲 + 双目激光鸟贴合胸口 | 流线型隐身无人侦察机 + 紫色能源座舱与翼面灯带 |

---

## 核心动画预览 / Live Animations (Orca 360px Retina HD)

| 待机巡逻 & 笑脸互动 (`idle`) | 悬停 16 姿态 3D 桶滚变形 (`jumping`) | 拖动隐身机推进 (`running-right`) | 工作中触手 & 太空桥 (`running`) |
| :---: | :---: | :---: | :---: |
| ![Idle](previews/soundwave-idle.gif) | ![Transform](previews/soundwave-jumping.gif) | ![UAV Flight](previews/soundwave-running-right.gif) | ![Working Tentacles & Space Bridge](previews/soundwave-running.gif) |

### Codex Desktop v2 专属经典台词徽标 / Codex v2 Exclusive Quotes

![Codex v2 Quotes](previews/codex-v2-quotes.png)

---

## 状态与 Orca / Codex 操作对应表 / State Mapping

| Row | 状态名 | 触发条件（Orca 原生底栏 / Codex） | 动画表现 |
| :---: | :--- | :--- | :--- |
| R0 | `idle` | 空闲待机（无拖动、无悬停、无活跃 Agent） | 激光鸟从胸口分步展开起飞出画巡逻 → 声波 5 帧丝滑抬臂接住 → 激光鸟停臂歪头对视，声波面罩亮起霓虹 `:)` 笑脸回应 → 起飞折返精准归位胸口 |
| R1 | `running-right` | 按住桌宠**向右拖动** | 隐身无人侦察机高速右飞（4 层动态紫色推进尾焰 + 翼尖涡流拖尾 + 机头激波气流） |
| R2 | `running-left` | 按住桌宠**向左拖动** | 隐身无人侦察机高速左飞（严格水平镜像） |
| R3 | `waving` | 问候态（Codex / 备用） | 霓虹 `:)` 笑脸面罩 + **`SOUNDWAVE SUPERIOR.`** 徽标 *(Codex v2)* |
| R4 | `jumping` | 鼠标**悬停**在桌宠上 | **16 姿态纯手绘 3D 桶滚变形**（面部后翻藏入尾部、双臂肩甲展为机翼、双腿并拢为机头，顺时针 180° 桶滚无缝翻身切入侦察机 → 停顿展示 → 逆向变形回人形） |
| R5 | `failed` | 任务失败态（Codex / 备用） | 红色裂纹预警面罩 + 电弧过载 + **`AUTOBOTS INFERIOR.`** 徽标 *(Codex v2)* |
| R6 | `waiting` | 任一 Agent 等待确认 / 输入 | 稳态待机 + 紫色呼吸 `?` 声呐提示徽标 |
| R7 | `running` | 任一 Agent 正在工作 | **双阶段循环**：腰侧伸出双根手绘金属拉丝机械触手扭动探测 → 倒放收回 → 抬掌在手心凭空展开蓝绿柔光 **TFP 太空桥传送门** → 旋转保持后收拢消失 |
| R8 | `review` | Agent 完成任务待查看 | **Orca 版**与 `idle` 同步避免长驻卡态；**Codex v2 版**展示霓虹 `:)` 笑脸 + **`SOUNDWAVE SUPERIOR.`** |
| R9–R10 | `look-directions` *(Codex v2)* | 鼠标移动 360° 眼球追踪 | 16 方向声呐靶标面罩追踪（每 22.5° 一帧） |

---

## 快速安装 / Installation

### 方式 A：Orca 原生 Sidekick（推荐下载 360px Retina 高清版）

1. 前往本仓库 [**Releases (`v5.0.0`)**](https://github.com/SHOCKY47/soundwave-tfp-pet/releases/tag/v5.0.0) 下载 Orca 360px 高清包：
   - `soundwave-tfp-s5-360.codex-pet`（`666×720px` 单帧，48 帧高帧率无振铃 PNG，24.17 MiB，Retina 1:1 清晰）
2. 解压得到包含 `pet.json` 和 `spritesheet.png` 的文件夹（或放入 `~/.codex/pets/`）。
3. 在 Orca 底栏点击宠物菜单 → **`导入 .codex-pet 包...`（Import `.codex-pet` bundle…）** → 选中解压后的文件夹即可。

### 方式 B：Codex Desktop / `codex-pets.net`（即装即用 · 标准 v2 `1536×2288` WebP）

已为 Codex Desktop 用户做好 **即装即用** 的标准 v2 精灵包（`1536×2288` 无损 WebP，496.3 KB，`spriteVersionNumber: 2`，含 16 方向 360° 面罩追踪与经典台词徽标）：

**社区站一键浏览与安装（`codex-pets.net`）：**
- **Soundwave (TFP · S5)**：https://codex-pets.net/#/pets/soundwave-tfp-s5
```bash
npx codex-pets add soundwave-tfp-s5
```

**macOS / Linux 一键直装脚本：**
```bash
curl -fsSL https://raw.githubusercontent.com/SHOCKY47/soundwave-tfp-pet/main/install-codex.sh | bash
```

**Windows (PowerShell) 一键直装脚本：**
```powershell
irm https://raw.githubusercontent.com/SHOCKY47/soundwave-tfp-pet/main/install-codex.ps1 | iex
```

**或手动安装：** 前往 [**Releases (`v5.0.0`)**](https://github.com/SHOCKY47/soundwave-tfp-pet/releases/tag/v5.0.0) 下载 `soundwave-tfp-s5-codex-v2.codex-pet`，解压放入 `~/.codex/pets/` 后刷新 Codex 宠物列表即可；也可直接复制本仓库 [`pets/codex-v2/soundwave-tfp-s5/`](pets/codex-v2/soundwave-tfp-s5/) 目录。

---

## 从源码重新构建 / Build from Source

本项目使用纯 Python（Pillow + NumPy）进行确定性手绘分层合成、实绘纹理沿样条无缝映射、预乘 Alpha HAMMING 无过锐缩放以及全套像素级质量门禁校验，可 100% 复现全部精灵表与动图：

```bash
pip install -r requirements.txt

# 1. 构建 Orca 360px Retina 高清版与预览动图
python3 scripts/build_soundwave_native_360.py

# 2. 构建标准 Codex Desktop / codex-pets.net v2 (1536x2288 无损 WebP)
python3 scripts/build_soundwave_codex_v2.py

# 3. 运行全套像素一致性与压缩包完整性自动化校验
python3 scripts/verify_soundwave_all.py
```

---

## 目录结构 / Repository Layout

```text
soundwave-tfp-pet/
├── pets/codex-v2/soundwave-tfp-s5/  # 标准 Codex v2 (1536x2288 WebP) 即装即用成品包
├── previews/                        # README 静态双形态原画、动作 GIF 与台词预览图
├── scripts/
│   ├── build_soundwave_native_360.py  # Orca 360px Retina HD 核心构建脚本
│   ├── build_soundwave_codex_v2.py    # 标准 Codex v2 (1536x2288 WebP) 导出脚本
│   └── verify_soundwave_all.py        # 自动化像素门禁与包完整性校验脚本
├── src/
│   ├── layers/                      # S5 手绘分层母版（主体、激光鸟、抬臂、手绘触手纹理、太空桥、UAV）
│   └── rgba/                        # 16 姿态手绘 3D 桶滚变形与激光鸟起降逐帧透明原画
├── install-codex.sh                 # macOS / Linux 一键安装脚本
├── install-codex.ps1                # Windows PowerShell 一键安装脚本
├── requirements.txt
└── LICENSE
```

---

## 姊妹作品 / Companion Project

- **震荡波 / Shockwave (Transformers: Prime)**：https://github.com/SHOCKY47/shockwave-tfp-pet

---

## 免责声明 / Disclaimer

本项目为粉丝向非商业开源作品，灵感源自《变形金刚：领袖之证》（Transformers: Prime）中的声波（Soundwave）与激光鸟（Laserbeak）角色，所有相关角色版权归原版权方 Hasbro / Takara Tomy 所有。代码与构建脚本基于 MIT 协议开源。
