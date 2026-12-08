---
sidebar_position: 10
---

# 工具学习演示 {#tool-learning-demo}


:::warning 历史示例：应用源码未提供
本仓库不包含这个独立应用，也没有配置外部示例仓库。下方命令、输出和效果是历史资料，不能直接从当前源码目录运行，本次也未完成端到端验证。部分命令使用固定记忆库 ID 或可能覆盖本地文件，模型调用可能产生费用；记忆库名称和标签不能代替身份认证或授权。历史 Docker 端口映射可能将服务暴露到网络，应配置认证并限制访问。相关适配器源码可能仍在本仓库。

如需使用当前项目进行 API 实操，请查看[业务场景与使用示例](/developer/business-scenarios)和 [API 快速开始](/developer/api/quickstart)。
:::


一个交互式 Streamlit 演示，展示 MemoraNexus 如何帮助 LLM 在工具名称模糊时确定应使用哪个工具。

## 问题所在 {#the-problem}

在使用 tool/function 调用构建 AI 智能体时，工具名称和描述并不总是清晰明了。一个 LLM 可能会在名称相似的工具之间随机选择，从而导致行为错误。

## 场景 {#the-scenario}

此演示模拟了一个 **客户服务路由系统** ，包含两个渠道：

| 工具 | 描述（LLM 所看到的） | 实际目的（隐藏） |
|------|--------------------------------|------------------------|
| `route_to_channel_alpha` | "将适当类型的请求路由到 Alpha 频道" | 财务问题（退款、计费、付款） |
| `route_to_channel_omega` | "将适当类型的请求路由到 Omega 频道" | 技术问题（缺陷、功能、错误） |

描述是 **故意模糊的**！在没有先验知识的情况下，LLM 必须猜测哪个通道处理什么。

## 解决方案：与 MemoraNexus 一起学习 {#the-solution-learning-with-memoranexus}

使用 MemoraNexus 记忆：
1. **存储路由反馈** 关于哪个渠道处理哪种请求类型
2. **检索已学习的知识** 在进行路由决策时
3. **参考已检索到的反馈选择路由**，再核对结果

## 快速入门 {#quick-start}

### 前提条件 {#prerequisites}

> 下方历史 Docker 命令没有使用 `--pull never`，并在下一步设置密钥前引用密钥。应先确认可信的本地镜像并安全配置凭据；本项目未配置公共镜像。

1. **MemoraNexus 服务器** 正在运行 (Docker):
```bash
docker run -d -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_PROVIDER=openai \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  memoranexus:local
```

2. **OpenAI API 密钥**:
```bash
export OPENAI_API_KEY=your-key-here
```

### 运行演示 {#run-the-demo}

```bash
./run.sh
```

或手动：
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 如何使用演示 {#how-to-use-the-demo}

### 步骤 1：无记忆测试（基线） {#step-1-test-without-memory-baseline}

1. 选择 **财务请求** （例如，“我需要退款……”）
2. 点击 **路由请求**
3. 观察："Without MemoraNexus" 列可能会路由错误

### 步骤 2：路由第一位客户并学习 {#step-2-route-first-customer-and-learn}

1. 路由一位客户 → 两个 LLM 同时路由
2. 反馈会自动存储到 MemoraNexus
3. 检查实际写入操作的状态和结果，再使用该记忆

### 步骤 3：使用记忆进行测试 {#step-3-test-with-memory}

1. 选择另一个请求（财务或技术）
2. 点击 **路由请求**
3. 检查“带有 MemoraNexus”列的路由结果，并与预期逐项核对

### 步骤 4：查看统计信息 {#step-4-view-statistics}

- 查看“无记忆”与“有 MemoraNexus”之间的准确率对比
- 回顾测试历史以查看随时间的改进

## 演示功能 {#demo-features}

- **并排对比**: 查看有记忆和无记忆的路由结果
- **预定义测试请求**: 金融和技术场景
- **自定义请求**: 输入您自己的客户请求
- **记忆探索器**: 直接查询存储的路由知识
- **实时统计**: 跟踪准确率提升

## 关键见解 {#key-insight}

> 即使工具名称和描述未能揭示其用途，MemoraNexus 也能让 LLM **从经验中学习** 了解针对哪种类型的请求使用哪种工具。

这在以下场景中尤其有价值：
- 具有遗留工具名称的企业系统
- 具有通用名称工具的多租户系统
- 需要学习组织特定工作流的智能体

## 配置 {#configuration}

| 设置 | 默认 | 描述 |
|---------|---------|-------------|
| 模型 | gpt-4o-mini | LLM 路由决策模型 |
| 温度（无记忆） | 0.7 | 基线测试的随机性 |
| MemoraNexus API URL | http://localhost:8888 | MemoraNexus 服务器 URL |

## 文件 {#files}

- `app.py` \- 主 Streamlit 应用程序
- `requirements.txt` \- Python 依赖项
- `run.sh` \- 带有依赖检查的启动脚本
- `README.md` \- 此文件
