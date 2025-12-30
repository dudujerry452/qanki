# Terminal Anki - Quick Reference

## 启动方式

### 直接学习（默认）
```bash
python3 terminal_anki.py
```
- 运行即学习
- 自动循环
- 按 `q` 或 `Ctrl+C` 退出

### 菜单模式
```bash
python3 terminal_anki.py --menu
```
- 管理 decks
- 修改设置
- 选择 deck

## 学习快捷键

| 键 | 功能 |
|---|---|
| `Space` | 翻卡（查看答案） |
| `1` | Again（完全不会） |
| `2` | Hard（困难） |
| `3` | Good（良好） |
| `4` | Easy（简单） |
| `q` | 退出并保存 |
| `Ctrl+C` | 退出并保存 |

## 菜单快捷键

### 主菜单
- `1` - Start Learning
- `2` - Select Deck
- `3` - Manage Decks
- `4` - Settings
- `0` - Exit

### 设置菜单
- `1` - New cards per day
- `2` - Review cards per day
- `3` - Show phonetic (ON/OFF)
- `4` - Show example (ON/OFF)
- `5` - Auto audio (ON/OFF)
- `0` - Return

### Deck管理
- `1` - Import
- `2` - Export
- `3` - Delete
- `0` - Return

## 评分规则

| 评分 | 下次复习 | 说明 |
|---|---|---|
| 1 (Again) | 很快 | 重置进度，需要重新学习 |
| 2 (Hard) | 1-3天 | 记得不牢，减少间隔 |
| 3 (Good) | 6天+ | 正常掌握，按算法增长 |
| 4 (Easy) | 10天+ | 完全掌握，间隔加速增长 |

## 文件结构

```
qanki/
├── terminal_anki.py        # 主程序
├── anki_package.py         # Deck管理
├── coca_parser.py          # COCA解析
├── config.json             # 配置文件
├── vocab.db                # 学习数据库
└── decks/                  # .apkg 包目录
    ├── COCA_0001-1000.apkg
    ├── COCA_1001-2000.apkg
    └── ...
```

## 常见操作

### 首次使用
```bash
python3 terminal_anki.py --menu
> 3  # Manage Decks
> 1  # Import
# 输入: decks/COCA_0001-1000.apkg
# 输入deck名称
> 0  # Return
> 1  # Start Learning
```

### 导入更多decks
```bash
python3 terminal_anki.py --menu
> 3  # Manage Decks
> 1  # Import
# 输入包路径和名称
```

### 切换deck
```bash
python3 terminal_anki.py --menu
> 2  # Select Deck
# 选择deck编号
```

### 修改每日新词数量
```bash
python3 terminal_anki.py --menu
> 4  # Settings
> 1  # New cards per day
# 输入新值（如: 30）
```

### 导出进度
```bash
python3 terminal_anki.py --menu
> 3  # Manage Decks
> 2  # Export
# 选择deck，输入输出路径
```

## 学习技巧

1. **每天坚持** - 少量多次比一次大量更有效
2. **诚实评分** - 根据真实掌握程度评分
3. **及时复习** - 按时完成复习卡片
4. **循序渐进** - 从 COCA 1-1000 开始

## 数据安全

- ✅ 每次评分后自动保存到数据库
- ✅ 按 `q` 或 `Ctrl+C` 退出时已保存
- ✅ 可随时导出为 .apkg 备份
- ✅ config.json 保存所有设置

## 故障排除

### 没有deck
```bash
python3 terminal_anki.py --menu
> 3 > 1  # Import deck
```

### 找不到.apkg文件
```bash
ls decks/*.apkg
# 确保有COCA包文件
```

### 重置所有数据
```bash
rm vocab.db config.json
python3 terminal_anki.py --menu
# 重新导入
```

## 版本历史

- **v3.3** - 直接学习模式、按q退出
- **v3.2** - 极简UI、颜色简化
- **v3.1.1** - 单键菜单、移除占位符
- **v3.1** - Deck系统集成
- **v3.0** - Anki包格式支持
- **v2.1** - 单键输入
- **v2.0** - 设置系统
- **v1.0** - 基础功能

---

**快速上手**:
```bash
python3 terminal_anki.py
```

**需要帮助**: 查看文档
- DIRECT_LEARNING_v3.3.md - 直接学习模式说明
- MINIMAL_UI_v3.2.md - UI精简说明
- UPGRADE_v3.1.md - Deck系统说明
