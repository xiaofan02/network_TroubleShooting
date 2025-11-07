# AI网络诊断平台 - 使用说明

## 📖 项目简介

这是一个基于AI的自主网络诊断系统，能够：
- ✅ 与用户对话，收集网络故障信息
- ✅ 自动生成Python诊断脚本
- ✅ 自动执行脚本并收集结果
- ✅ 登录网络设备执行命令
- ✅ **路由协议智能诊断（OSPF、BGP、EIGRP、RIP、ISIS等）**
- ✅ 代码出错时自动修复
- ✅ 准确定位问题并给出解决方案

支持设备：Cisco、华为、H3C、锐捷、Juniper、飞塔

---

## 🚀 快速开始

### 1️⃣ 安装依赖

首先安装所需的Python包：

```bash
pip install -r requirements.txt
```

### 2️⃣ 配置API

编辑 `config.json` 文件，填入您的第三方AI API信息：

```json
{
    "api": {
        "url": "您的API URL",
        "key": "您的API KEY",
        "model": "gpt-4"
    }
}
```

### 3️⃣ 启动平台

**Windows用户：**
双击 `start.bat` 启动

**或者手动运行：**
```bash
python main.py
```

### 4️⃣ 访问Web界面

启动成功后，在浏览器中访问：
```
http://127.0.0.1:5000
```

有两种诊断模式：
- **智能诊断**：通过对话方式诊断各类网络问题
- **路由协议诊断**：专业的路由协议（OSPF/BGP/EIGRP等）诊断工具

---

## 📁 项目结构

```
Network Troubleshooting/
├── ai_engine/              # AI引擎模块
│   └── api_client.py      # 第三方API客户端
├── chat/                   # 对话管理模块
│   └── manager.py         # 对话管理器
├── script_gen/             # 脚本生成模块
│   └── generator.py       # 动态脚本生成器
├── executor/               # 执行引擎
│   ├── runner.py          # Python脚本执行器
│   └── device.py          # 网络设备登录执行器
├── routing/                # 路由协议诊断模块 (NEW)
│   └── protocol_diagnosis.py  # 多协议诊断工具
├── self_heal/              # 自我修复模块
│   └── debugger.py        # 错误分析和代码修复
├── web/                    # Web界面
│   ├── app.py             # Flask后端
│   ├── templates/         # HTML模板
│   │   ├── index.html    # 智能诊断页面
│   │   └── routing.html  # 路由协议诊断页面 (NEW)
│   └── static/            # 静态资源（CSS/JS）
│       └── js/
│           ├── main.js   # 主页面交互
│           └── routing.js # 路由诊断交互 (NEW)
├── scripts/                # 动态生成的脚本存储目录
├── config.json            # 配置文件
├── devices_config.json    # 设备配置文件 (可选)
├── requirements.txt       # 依赖列表
├── main.py               # 主程序入口
└── start.bat             # Windows启动脚本
```

---

## 💡 使用流程

### 模式1：智能诊断（通用网络问题）

#### 步骤1：描述问题

在Web界面中输入网络问题描述，例如：
```
内网访问192.168.1.100服务器很慢，但访问其他服务器正常
```

### 步骤2：回答AI问题

AI会向您提出3-5个关键问题，帮助收集信息：
- 问题影响范围（单个设备还是所有设备）
- 故障时间（什么时候开始）
- 网络拓扑信息
- 等等...

### 步骤3：生成诊断计划

回答完问题后，点击"生成诊断计划"按钮，AI会：
1. 分析您的问题和回答
2. 制定详细的诊断步骤
3. 显示诊断计划

### 步骤4：执行诊断

点击"开始执行诊断"，系统会：
1. 自动生成Python诊断脚本
2. 执行脚本并收集结果
3. 如果脚本出错，自动修复并重试
4. 登录网络设备执行命令（如需要）
5. 分析结果，定位问题原因
6. 给出解决方案

---

## 🔧 配置说明

### config.json 配置项

```json
{
    "api": {
        "url": "API地址",              // 必填：您的AI API URL
        "key": "API密钥",               // 必填：您的API KEY
        "model": "gpt-4"               // 可选：使用的模型
    },
    "devices": {
        "default_username": "admin",   // 默认设备用户名
        "default_password": "",        // 默认设备密码（建议留空，使用时输入）
        "timeout": 30,                 // 连接超时时间（秒）
        "supported_vendors": [         // 支持的设备厂商
            "cisco", "huawei", "h3c", "ruijie", "juniper", "fortinet"
        ]
    },
    "web": {
        "host": "127.0.0.1",          // Web服务器地址
        "port": 5000,                 // Web服务器端口
        "debug": true                 // 调试模式
    },
    "scripts": {
        "save_path": "./scripts",     // 脚本保存路径
        "max_retry": 3                // 脚本修复最大重试次数
    }
}
```

---

## 🛠️ 核心功能

### 1. AI对话引擎
- 智能引导用户描述问题
- 自动收集关键信息
- 理解模糊描述（"网络慢"、"卡顿"等）

### 2. 动态脚本生成
- 根据诊断需求自动生成Python脚本
- 包含完整的注释和异常处理
- 脚本自动保存到 `scripts/` 目录

### 3. 自动执行
- 自动运行生成的诊断脚本
- 捕获输出和错误信息
- 超时保护机制

### 4. 自我修复
- 检测脚本执行错误
- AI自动分析错误原因
- 自动修复代码并重新执行
- 最多重试3次

### 5. 设备登录
- 支持SSH登录多种网络设备
- 批量执行设备命令
- 自动收集命令输出

---

## 📝 使用示例

### 示例1：网络连通性诊断

**用户输入：**
```
无法ping通192.168.10.20
```

**AI诊断流程：**
1. 询问：是否所有设备都无法ping通？
2. 询问：该IP是什么设备？
3. 生成诊断计划：
   - 步骤1：本地网络配置检查
   - 步骤2：Ping测试
   - 步骤3：Traceroute路径追踪
   - 步骤4：ARP表检查
   - 步骤5：登录网关查看接口状态
4. 自动执行并给出结论

### 示例2：网站访问慢

**用户输入：**
```
访问www.example.com很慢
```

**AI诊断流程：**
1. 询问关键信息
2. 生成诊断计划：
   - DNS解析测试
   - Ping延迟测试
   - Traceroute路径分析
   - 带宽测试
   - 登录出口路由器检查流量
3. 定位问题（例如：DNS解析慢）
4. 给出解决方案（修改DNS服务器）

### 模式2：路由协议诊断（专业诊断）

访问 `http://127.0.0.1:5000/routing` 进入路由协议诊断页面。

#### 步骤1：选择路由协议

支持以下路由协议：
- **OSPF** - Open Shortest Path First
- **BGP** - Border Gateway Protocol
- **EIGRP** - Enhanced Interior Gateway Routing Protocol
- **RIP** - Routing Information Protocol
- **IS-IS** - Intermediate System to Intermediate System
- **静态路由** - Static Routes
- **全部路由** - All Routing Protocols

可以选择多个协议同时诊断。

#### 步骤2：配置设备

两种方式：

**方式1：从配置文件加载**
1. 创建 `devices_config.json` 文件：
```json
{
  "devices": [
    {
      "ip": "10.1.40.77",
      "username": "admin",
      "password": "your_password",
      "type": "cisco",
      "description": "核心交换机1"
    },
    {
      "ip": "10.1.40.78",
      "username": "admin",
      "password": "your_password",
      "type": "cisco",
      "description": "核心交换机2"
    }
  ]
}
```
2. 点击"从配置文件加载"按钮

**方式2：手动添加设备**
1. 点击"手动添加设备"按钮
2. 填写设备信息：IP、用户名、密码、设备类型、描述
3. 可添加多个设备

#### 步骤3：开始诊断

1. 点击"开始诊断"按钮
2. 系统会：
   - 连接到每台设备
   - 执行对应协议的诊断命令
   - 收集所有输出
   - 使用AI分析结果
   - 生成诊断报告

#### 步骤4：查看报告

诊断完成后可以：
- 查看AI分析报告
- 查看完整诊断数据
- 下载报告到本地

### 示例3：OSPF邻居建立失败诊断

**问题描述**：两台路由器的OSPF邻居关系无法建立

**操作步骤**：
1. 访问路由协议诊断页面
2. 选择"OSPF"协议
3. 添加两台路由器设备
4. 点击"开始诊断"

**诊断结果示例**：
```
问题诊断：
1. 设备1的OSPF Hello interval为10秒
2. 设备2的OSPF Hello interval为30秒
3. Hello/Dead时间不匹配导致邻居无法建立

根本原因：
OSPF邻居建立要求Hello和Dead时间必须匹配

解决方案：
统一两台设备的OSPF定时器配置：
Router1:
  interface GigabitEthernet0/0
    ip ospf hello-interval 10
    ip ospf dead-interval 40

Router2:
  interface GigabitEthernet0/0
    ip ospf hello-interval 10
    ip ospf dead-interval 40

验证方法：
执行 show ip ospf neighbor 查看邻居状态是否变为FULL
```

---

## ⚠️ 注意事项

1. **API配置**：必须先配置有效的AI API才能使用
2. **网络权限**：执行网络诊断需要相应的系统权限
3. **设备凭证**：登录设备时需要提供正确的用户名和密码
4. **防火墙**：确保可以SSH连接到目标设备
5. **代码审查**：自动生成的脚本建议先审查再执行（特别是生产环境）

---

## 🐛 故障排除

### 问题1：无法启动
- 检查Python版本（需要3.8+）
- 检查依赖是否安装：`pip list`
- 查看错误信息

### 问题2：API调用失败
- 确认config.json中的API URL和KEY正确
- 检查网络连接
- 确认API有足够的额度

### 问题3：无法连接设备
- 检查设备IP是否可达
- 确认SSH服务已启用
- 验证用户名和密码
- 检查设备类型是否正确

### 问题4：脚本执行失败
- 查看错误信息
- 检查系统权限
- 确认网络连接
- 系统会自动尝试修复，等待重试

---

## 📞 技术支持

如遇到问题，请检查：
1. config.json 配置是否正确
2. 依赖包是否完整安装
3. 网络连接是否正常
4. 错误日志信息

---

## 📄 许可证

本项目仅供学习和内部使用。

---

**祝您使用愉快！🎉**