"""
AI网络诊断平台 - 主程序入口
快速启动入口文件
"""
import os
import sys
import json

# 设置编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def check_config():
    """检查配置文件"""
    config_path = 'config.json'

    if not os.path.exists(config_path):
        print("❌ 配置文件不存在！")
        return False

    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    # 检查API配置
    if config['api']['url'] == '请填入您的API URL':
        print("⚠️  警告：请先在 config.json 中配置您的API URL和KEY")
        print("   配置文件路径：config.json")
        return False

    return True


def check_dependencies():
    """检查依赖包"""
    required_packages = ['flask', 'requests', 'netmiko']
    missing = []

    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)

    if missing:
        print(f"❌ 缺少依赖包：{', '.join(missing)}")
        print("   请运行：pip install -r requirements.txt")
        return False

    return True


def main():
    """主函数"""
    print("=" * 60)
    print("🚀 AI网络诊断平台")
    print("=" * 60)
    print()

    # 检查配置
    print("📋 检查配置...")
    if not check_config():
        print("\n启动失败！请先配置 config.json 文件。")
        input("\n按回车键退出...")
        return

    # 检查依赖
    print("📦 检查依赖包...")
    if not check_dependencies():
        print("\n启动失败！请先安装依赖包。")
        input("\n按回车键退出...")
        return

    print("✅ 所有检查通过！")
    print()

    # 启动Web应用
    print("🌐 启动Web服务器...")
    print()

    # 导入并运行Flask应用
    from web.app import app, load_config

    config = load_config()
    host = config['web']['host']
    port = config['web']['port']

    print(f"✨ 服务器已启动！")
    print(f"📍 访问地址：http://{host}:{port}")
    print(f"💡 提示：按 Ctrl+C 停止服务器")
    print("=" * 60)
    print()

    # 运行Flask应用
    app.run(
        host=host,
        port=port,
        debug=config['web']['debug']
    )


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 服务器已停止")
    except Exception as e:
        print(f"\n❌ 发生错误：{e}")
        input("\n按回车键退出...")