"""
快速OSPF诊断工具 - 从配置文件读取设备信息
直接运行，无需手动输入设备信息
"""
import json
import sys
import os
from ospf_diagnosis import OSPFDiagnosis


def load_devices_config(config_file='devices_config.json'):
    """加载设备配置文件"""
    if not os.path.exists(config_file):
        print(f"❌ 配置文件不存在: {config_file}")
        print("\n请创建 devices_config.json 文件，格式如下：")
        print("""
{
  "devices": [
    {
      "ip": "10.1.40.77",
      "username": "admin",
      "password": "your_password",
      "type": "cisco",
      "description": "核心交换机1"
    }
  ]
}
        """)
        return None

    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)

    return config


def main():
    """主函数"""
    print("="*60)
    print("🚀 快速OSPF诊断工具 (从配置文件)")
    print("="*60)

    # 加载设备配置
    print("\n[1/3] 加载设备配置...")
    config = load_devices_config()

    if not config or 'devices' not in config:
        print("❌ 无法加载设备配置")
        return

    devices = config['devices']
    print(f"✅ 成功加载 {len(devices)} 台设备")

    # 显示设备列表
    print("\n📋 设备列表:")
    for i, device in enumerate(devices, 1):
        desc = device.get('description', '无描述')
        print(f"  {i}. {device['ip']} ({device['type']}) - {desc}")

    # 确认
    print("\n" + "="*60)
    confirm = input("是否开始诊断这些设备？(y/n): ").strip().lower()

    if confirm != 'y':
        print("已取消诊断。")
        return

    # 运行诊断
    try:
        print("\n[2/3] 开始诊断...")
        diagnosis_tool = OSPFDiagnosis()
        report = diagnosis_tool.run_diagnosis(devices)

        # 自动保存报告
        print("\n[3/3] 保存诊断报告...")
        options = config.get('options', {})
        auto_save = options.get('auto_save_report', True)

        if auto_save:
            filename = options.get('report_filename', 'ospf_diagnosis_report.txt')
            diagnosis_tool.save_report(report, filename)

        print("\n✅ 诊断完成！")

    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断诊断")
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()