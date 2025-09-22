# 环境管理快速参考

## 🚀 一键安装命令

### Python虚拟环境（推荐）
```bash
# 完整流程
git clone <项目地址>
cd markdown-converter
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
python main.py
```

### Conda环境
```bash
# 完整流程
git clone <项目地址>
cd markdown-converter
conda env create -f environment.yml
conda activate markdown-converter
python main.py
```

## 📋 环境对比速查

| 特性 | Python venv | Conda |
|------|-------------|-------|
| **适用场景** | 简单项目 | 复杂项目 |
| **学习成本** | 低 | 中 |
| **安装大小** | 小 | 大 |
| **启动速度** | 快 | 慢 |
| **依赖管理** | 基础 | 强大 |

## 🎯 选择建议

- **新手** → Python venv
- **数据科学** → Conda
- **简单项目** → Python venv
- **复杂依赖** → Conda

## 🔧 常用命令

### Python venv
```bash
# 创建环境
python -m venv venv

# 激活环境
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 退出环境
deactivate

# 删除环境
rm -rf venv  # Linux/Mac
rmdir /s venv  # Windows
```

### Conda
```bash
# 创建环境
conda create -n myenv python=3.9

# 激活环境
conda activate myenv

# 退出环境
conda deactivate

# 删除环境
conda env remove -n myenv

# 列出环境
conda env list
```

## ⚠️ 常见问题

1. **虚拟环境激活失败**
   - 检查Python版本：`python --version`
   - 重新创建环境：`python -m venv venv --clear`

2. **Conda环境创建失败**
   - 清理缓存：`conda clean --all`
   - 更新conda：`conda update conda`

3. **包安装失败**
   - 升级pip：`pip install --upgrade pip`
   - 使用国内源：`pip install -i https://pypi.tuna.tsinghua.edu.cn/simple/`
