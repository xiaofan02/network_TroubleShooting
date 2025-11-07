# OSPF自动诊断工具使用指南

## 🎯 工具简介

这个工具可以**自动登录网络设备，执行OSPF诊断命令，并使用AI分析问题**，无需手动操作！

---

## 📋 两种使用方式

### 方式1：交互式诊断（手动输入设备信息）

适合临时诊断少量设备。

**步骤：**

1. 双击运行 `ospf_diagnosis.bat`
2. 按提示输入设备数量
3. 逐个输入设备信息（IP、用户名、密码、类型）
4. 确认后开始自动诊断
5. 查看AI分析报告

**示例：**
```
请输入要诊断的设备数量: 2

--- 设备 1/2 ---
设备IP地址: 10.1.40.77
用户名 (默认: admin): cisco
密码: cisco
设备类型 (cisco/huawei/h3c/ruijie, 默认: cisco): cisco

--- 设备 2/2 ---
设备IP地址: 10.1.40.78
用户名 (默认: admin): cisco
密码: cisco
设备类型 (cisco/huawei/h3c/ruijie, 默认: cisco): cisco
```

---

### 方式2：快速批量诊断（从配置文件读取）

适合需要定期诊断相同设备的场景。

**步骤：**

1. **编辑 `devices_config.json` 文件**，填入设备信息：

```json
{
  "devices": [
    {
      "ip": "10.1.40.77",
      "username": "cisco",
      "password": "cisco",
      "type": "cisco",
      "description": "核心交换机1"
    },
    {
      "ip": "10.1.40.78",
      "username": "cisco",
      "password": "cisco",
      "type": "cisco",
      "description": "核心交换机2"
    }
  ],
  "options": {
    "auto_save_report": true,
    "report_filename": "ospf_diagnosis_report.txt"
  }
}
```

2. **双击运行 `quick_ospf_diagnosis.bat`**
3. 确认设备列表后开始诊断
4. 自动保存诊断报告

---

## 🔍 诊断内容

工具会自动执行以下OSPF诊断命令：

| 命令 | 用途 |
|------|------|
| `show ip ospf neighbor` | 查看OSPF邻居状态 |
| `show ip ospf` | 查看OSPF进程信息 |
| `show ip route ospf` | 查看OSPF路由表 |
| `show ip ospf interface brief` | 查看OSPF接口状态 |
| `show ip ospf database` | 查看OSPF链路状态数据库 |
| `show running-config \| section router ospf` | 查看OSPF配置 |

---

## 🤖 AI分析报告

AI会自动分析以上输出，并提供：

1. **问题诊断**：发现了哪些问题？
2. **根本原因**：问题的根本原因是什么？
3. **解决方案**：具体的解决步骤（包括配置命令）
4. **验证方法**：如何验证问题已解决？

---

## 📁 输出文件

诊断完成后会生成报告文件，包含：
- 所有设备的命令执行原始输出
- AI分析报告和解决方案

默认文件名：`ospf_diagnosis_report.txt`

---

## ⚙️ 支持的设备类型

| 类型 | 说明 |
|------|------|
| `cisco` | Cisco IOS 设备 |
| `huawei` | 华为设备 |
| `h3c` | H3C 设备 |
| `ruijie` | 锐捷设备（类似Cisco） |
| `juniper` | Juniper 设备 |
| `fortinet` | 飞塔防火墙 |

---

## 🛠️ 故障排查

### 问题1：连接超时

**原因：**
- 设备IP不可达
- 防火墙阻止SSH连接
- SSH服务未启用

**解决：**
```bash
# 测试连接性
ping 10.1.40.77

# 检查SSH端口
telnet 10.1.40.77 22
```

### 问题2：认证失败

**原因：**
- 用户名或密码错误
- 设备要求enable密码

**解决：**
- 检查用户名密码是否正确
- 确保账号有足够权限

### 问题3：命令执行失败

**原因：**
- 设备不支持该命令（如非Cisco设备）
- 权限不足

**解决：**
- 检查设备类型是否配置正确
- 确保用户有特权模式权限

---

## 💡 使用技巧

1. **批量诊断**：使用 `devices_config.json` 方式可以一次诊断多台设备
2. **定期检查**：将配置文件保存好，定期运行诊断脚本
3. **报告存档**：每次诊断会覆盖旧报告，建议重命名保存重要报告
4. **自定义命令**：可以在 `devices_config.json` 中修改 `ospf_commands` 列表

---

## 📞 示例场景

### 场景：OSPF邻居无法建立

**操作步骤：**
1. 配置 `devices_config.json`，添加两台邻居设备
2. 运行 `quick_ospf_diagnosis.bat`
3. AI会自动分析邻居状态，并指出：
   - 是否是网络层问题（Area不匹配）
   - 是否是认证问题
   - 是否是Hello/Dead定时器不匹配
   - 具体解决配置命令

**预期输出：**
```
问题诊断：
- 设备10.1.40.77的OSPF邻居状态为DOWN
- 设备10.1.40.78的OSPF邻居状态也为DOWN

根本原因：
- 两台设备的OSPF Area配置不一致
- 设备1配置为Area 0，设备2配置为Area 1

解决方案：
1. 在设备2上修改OSPF Area配置：
   router ospf 1
   network 10.1.40.0 0.0.0.255 area 0
2. 验证邻居状态：
   show ip ospf neighbor
```

---

## ✅ 完成！

现在您可以：
- 使用 `ospf_diagnosis.bat` 进行交互式诊断
- 使用 `quick_ospf_diagnosis.bat` + `devices_config.json` 进行快速批量诊断
- 获得AI提供的专业分析和解决方案

**不再需要手动登录设备！一切自动化！** 🎉