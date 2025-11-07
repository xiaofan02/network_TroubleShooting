"""
测试更新后的API客户端
"""
import json
from ai_engine.api_client import AIClient

# 加载配置
with open('config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

# 创建客户端实例
client = AIClient(
    api_url=config['api']['url'],
    api_key=config['api']['key'],
    model=config['api']['model']
)

print("正在测试API连接...")
print("使用的API: " + config['api']['url'])
print("使用的模型: " + config['api']['model'])
print("\n发送测试消息...\n")

# 发送测试消息
response = client.chat("你好，请简单介绍一下你自己。")

print("=" * 60)
print("API响应:")
print("=" * 60)
print(response)
print("=" * 60)
print("\n测试完成!")