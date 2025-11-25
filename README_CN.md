# genlog - AI驱动的变更日志生成器

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

使用Git提交信息和AI自动生成专业的变更日志。

[中文文档](./README_CN.md) | [English](./README.md)

## 特性

- 🐍 Python脚本实现，跨平台兼容性更好，JSON处理更健壮
- 🤖 集成AI（支持OpenAI兼容API）生成高质量变更日志
- 📝 自动按类别分组（Features、Fixes、Improvements等）
- 🔄 增量生成，只处理新提交
- 🎯 支持多种LLM模型
- 📚 基于历史变更日志保持风格一致性

## 快速安装

### 方法一：一键安装（推荐）

在任意Git仓库中运行以下命令：

```bash
curl -s https://raw.githubusercontent.com/BrowseWiki/genlog/main/genlog.py -o genlog.py
```

### 方法二：手动下载

```bash
git clone https://github.com/BrowseWiki/genlog.git
cd genlog
cp genlog.py /path/to/your/project/
```

## 使用方法

### 1. 配置环境变量

在使用前，请设置以下环境变量：

```bash
export LLM_API_HOST="https://api.openai.com/v1"  # 或其他兼容OpenAI API的地址
export LLM_API_KEY="your-api-key-here"          # 你的API密钥
export LLM_API_MODEL="gpt-4o-mini"              # 使用的模型
```

**支持的LLM服务：**
- OpenAI (GPT-4, GPT-3.5等)
- 其他兼容OpenAI API的服务 (如Azure OpenAI, 本地部署的模型等)

### 2. 生成变更日志

在Git仓库根目录运行：

```bash
python3 genlog.py
```

脚本会自动：
- 检测上次生成的变更日志位置
- 获取新的Git提交信息
- 调用AI生成专业格式的变更日志
- 保存到 `changelog/YYYYMMDD-COMMITHASH.md` 文件中

### 3. 查看生成的变更日志

```bash
# 查看最新变更日志
cat changelog/$(ls changelog/ | sort | tail -n 1)

# 查看所有变更日志
ls -la changelog/
```

## 示例输出

生成的变更日志格式如下：

```markdown
## Features
- Add user authentication system (#123)
- Implement dark mode toggle (#456)

## Fixes
- Fix memory leak in data processing (#789)
- Resolve login timeout issue (#101)

## Improvements
- Optimize database queries for better performance
- Update documentation with new API endpoints
```

## 依赖项

**必需：**
- `python3` (仅需标准库，无需pip安装)
- `git` - 获取提交信息

## 工作原理

1. **检测变更范围** - 自动找到上次生成变更日志后的新提交
2. **提取Git日志** - 获取提交信息（哈希、消息、作者）
3. **AI处理** - 发送给LLM生成专业的变更日志格式
4. **风格一致性** - 参考之前的变更日志保持格式统一
5. **保存输出** - 生成带时间戳和提交哈希的文件名

## 高级用法

### 集成到CI/CD

可以添加到GitHub Actions或其他CI流程中：

```yaml
- name: Generate Changelog
  run: |
    export LLM_API_HOST="${{ secrets.LLM_API_HOST }}"
    export LLM_API_KEY="${{ secrets.LLM_API_KEY }}"
    export LLM_API_MODEL="gpt-4o-mini"
    python3 genlog.py
```

## 故障排除

### 常见问题

**Q: 提示"Missing required environment variables"**
A: 确保设置了所有必需的环境变量（LLM_API_HOST, LLM_API_KEY, LLM_API_MODEL）

**Q: 提示"Current directory is not a git repository"**
A: 请在Git仓库的根目录运行脚本

**Q: API调用失败**
A: 检查API密钥是否正确，网络连接是否正常，以及API端点是否可访问

**Q: 生成的变更日志质量不佳**
A: 尝试使用不同的模型，或调整temperature参数（需要修改脚本）

## 许可证

本项目采用 [Apache License 2.0](LICENSE) 开源协议。

## 贡献

欢迎提交Issue和Pull Request！

## 致谢

感谢所有为开源项目做出贡献的开发者。
