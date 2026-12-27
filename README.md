# Python 单机斗地主

一个仅使用 Python 标准库开发的三人斗地主小游戏。玩家与两名电脑对手对战，包含图形开始界面、随机发牌、抢地主、底牌分配、基础 AI、牌型校验和胜负判断。

## 功能

- 54 张牌随机洗牌，每人 17 张，保留 3 张地主底牌。
- 玩家可选择“抢地主”或“不抢”，电脑会根据手牌强度决策。
- 一轮叫牌后由最后一位抢地主的玩家成为地主；无人抢则自动重新发牌。
- 地主获得三张底牌并首先出牌。
- 支持单张、对子、三张、三带一、三带一对、顺子、连对、飞机、四带二、炸弹和王炸。
- 点击手牌选牌，支持提示、出牌、不出和重新开局。
- 自动判断地主或农民阵营获胜。

## 运行环境

- Python 3.10 或更高版本。
- 使用 Tkinter，无需安装第三方运行依赖。Windows 官方 Python 默认包含 Tkinter。

## 安装 Python 环境（Windows）

1. 打开 [Python 官方下载页面](https://www.python.org/downloads/)，下载 Python 3.10 或更高版本的 Windows 安装程序。
2. 运行安装程序，勾选 **Add python.exe to PATH**，再点击 **Install Now**。如果选择自定义安装，请保留 **pip** 和 **tcl/tk and IDLE** 组件，后者提供游戏所需的 Tkinter。
3. 安装完成后关闭并重新打开 PowerShell，执行以下命令检查 Python 和 Tkinter：

```powershell
python --version
python -c "import tkinter; print('Tkinter 可用')"
```

如果终端提示找不到 `python`，可以尝试 `py --version`；若仍无法使用，请重新运行安装程序，选择修改安装并配置 PATH。使用 `py` 启动时，将后文中的 `python` 替换为 `py` 即可。

### 创建虚拟环境（可选）

虚拟环境不是运行本项目的必要条件，但可以用来隔离不同项目的 Python 环境。在项目根目录执行：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

看到命令行前出现 `(.venv)` 即表示虚拟环境已激活。需要退出时执行 `deactivate`。

## 启动游戏

在项目根目录执行：

```powershell
python -m doudizhu
```

也可以安装为本地命令：

```powershell
python -m pip install -e .
doudizhu
```

## 操作说明

1. 在开始界面点击“开始游戏”。
2. 查看随机分发的 17 张手牌，选择“抢地主”或“不抢”。
3. 对局阶段点击手牌将其提起，再次点击可取消。
4. 点击“出牌”提交；无法或不想压过上家时点击“不出”。
5. 点击“提示”可自动选出一组合法牌。新一轮首家必须出牌。

## 运行测试

```powershell
python -m unittest discover -s tests -v
```

## 项目结构

```text
DouDiZhu/
├── doudizhu/
│   ├── __main__.py   # python -m doudizhu 入口
│   ├── ai.py         # 电脑叫牌与出牌策略
│   ├── cards.py      # 扑克牌、洗牌和发牌
│   ├── game.py       # 对局状态与回合控制
│   ├── rules.py      # 牌型识别和大小比较
│   └── ui.py         # Tkinter 图形界面
├── tests/            # 单元测试
├── pyproject.toml    # 项目与打包配置
└── README.md
```

这是轻量单机版，不包含联网、积分、加倍、春天和音效。叫牌采用简化的一轮抢地主规则，不提供多轮叫分。
