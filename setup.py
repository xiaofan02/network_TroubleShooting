"""
配置向导 - 帮助用户快速配置API信息
"""
import json
import os


def load_config():
    """加载现有配置"""
    config_path = 'config.json'
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def save_config(config):
    """保存配置"""
    config_path = 'config.json'
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)


def setup_wizard():
    """配置向导"""
    print("=" * 60)
    print("🔧 AI网络诊断平台 - 配置向导")
    print("=" * 60)
    print()

    # 加载现有配置
    config = load_config()

    if config:
        print("检测到已有配置文件。")
        print()
        print(f"当前API URL: {config['api']['url']}")
        print(f"当前API KEY: {config['api']['key'][:10]}..." if len(config['api']['key']) > 10 else config['api']['key'])
        print()

        choice = input("是否要修改配置？(y/n): ").strip().lower()
        if choice != 'y':
            print("\n✅ 保持现有配置")
            return
    else:
        # 创建默认配置
        config = {
            "api": {
                "url": "",
                "key": "",
                "model": "gpt-4"
            },
            "devices": {
                "default_username": "admin",
                "default_password": "",
                "timeout": 30,
                "supported_vendors": ["cisco", "huawei", "h3c", "ruijie", "juniper", "fortinet"]
            },
            "web": {
                "host": "127.0.0.1",
                "port": 5000,
                "debug": True
            },
            "scripts": {
                "save_path": "./scripts",
                "max_retry": 3
            }
        }

    print()
    print("请输入以下配置信息：")
    print("-" * 60)

    # 配置API URL
    print("\n1. API URL")
    print("   例如：https://api.openai.com/v1/chat/completions")
    api_url = input("   请输入：").strip()
    if api_url:
        config['api']['url'] = api_url

    # 配置API KEY
    print("\n2. API KEY")
    print("   例如：sk-xxxxxxxxxxxxxxxx")
    api_key = input("   请输入：").strip()
    if api_key:
        config['api']['key'] = api_key

    # 配置模型
    print("\n3. AI模型（可选，按回车使用默认：gpt-4）")
    print("   例如：gpt-4, gpt-3.5-turbo")
    model = input("   请输入：").strip()
    if model:
        config['api']['model'] = model

    # 配置Web端口
    print("\n4. Web服务器端口（可选，按回车使用默认：5000）")
    port = input("   请输入：").strip()
    if port and port.isdigit():
        config['web']['port'] = int(port)

    # 保存配置
    print()
    print("-" * 60)
    print("正在保存配置...")

    try:
        save_config(config)
        print()
        print("✅ 配置保存成功！")
        print()
        print("配置摘要：")
        print(f"  - API URL: {config['api']['url']}")
        print(f"  - API KEY: {config['api']['key'][:10]}..." if len(config['api']['key']) > 10 else config['api']['key'])
        print(f"  - 模型: {config['api']['model']}")
        print(f"  - Web端口: {config['web']['port']}")
        print()
        print("现在可以运行 start.bat 或 python main.py 启动平台！")

    except Exception as e:
        print(f"❌ 保存配置失败：{e}")


if __name__ == '__main__':
    try:
        setup_wizard()
        print()
        input("按回车键退出...")
    except KeyboardInterrupt:
        print("\n\n👋 配置已取消")
    except Exception as e:
        print(f"\n❌ 发生错误：{e}")
        input("\n按回车键退出...")