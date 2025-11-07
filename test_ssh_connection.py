"""
SSH连接测试工具
测试是否能够成功SSH连接到网络设备
"""
import json
from executor.device import DeviceExecutor


def test_connection(device_info):
    """测试单个设备连接"""
    print(f"\n{'='*60}")
    print(f"测试连接到: {device_info['ip']}")
    print(f"{'='*60}")
    print(f"用户名: {device_info['username']}")
    print(f"设备类型: {device_info.get('type', 'cisco')}")
    print()

    # 创建执行器
    executor = DeviceExecutor()

    # 尝试连接
    print("正在连接...")
    result = executor.connect(
        device_ip=device_info['ip'],
        username=device_info['username'],
        password=device_info['password'],
        device_type=device_info.get('type', 'cisco')
    )

    if result['success']:
        print(f"✅ 连接成功！")
        print(f"   消息: {result['message']}")

        # 测试执行一个简单命令
        print("\n正在测试命令执行...")
        test_result = executor.execute_command('show version')

        if test_result['success']:
            print("✅ 命令执行成功！")
            print("\n设备输出（前20行）：")
            print("-" * 60)
            output_lines = test_result['output'].split('\n')[:20]
            for line in output_lines:
                print(line)
            print("-" * 60)
        else:
            print(f"❌ 命令执行失败: {test_result['error']}")

        # 断开连接
        executor.disconnect()
        print("\n✅ 已断开连接")

        return True

    else:
        print(f"❌ 连接失败！")
        print(f"   原因: {result['message']}")
        print("\n可能的问题：")
        print("  1. 设备IP不可达（检查网络连接）")
        print("  2. SSH服务未启用（使用 'telnet IP 22' 测试）")
        print("  3. 用户名或密码错误")
        print("  4. 防火墙阻止连接")

        return False


def main():
    """主函数"""
    print("="*60)
    print("🔌 SSH连接测试工具")
    print("="*60)

    # 尝试从配置文件加载
    try:
        with open('devices_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
            devices = config.get('devices', [])

        if devices:
            print(f"\n从 devices_config.json 加载了 {len(devices)} 台设备")
            print("\n设备列表:")
            for i, device in enumerate(devices, 1):
                desc = device.get('description', '无描述')
                print(f"  {i}. {device['ip']} - {desc}")

            choice = input("\n选择要测试的设备编号 (或按Enter测试所有): ").strip()

            if choice:
                try:
                    idx = int(choice) - 1
                    if 0 <= idx < len(devices):
                        test_connection(devices[idx])
                    else:
                        print("❌ 无效的设备编号")
                except ValueError:
                    print("❌ 请输入有效的数字")
            else:
                # 测试所有设备
                success_count = 0
                for device in devices:
                    if test_connection(device):
                        success_count += 1

                print("\n" + "="*60)
                print(f"测试完成: {success_count}/{len(devices)} 台设备连接成功")
                print("="*60)

        else:
            print("\n❌ devices_config.json 中没有设备配置")
            manual_test()

    except FileNotFoundError:
        print("\n❌ 未找到 devices_config.json 文件")
        print("将进行手动测试...\n")
        manual_test()


def manual_test():
    """手动输入设备信息进行测试"""
    device_ip = input("设备IP地址: ").strip()
    device_username = input("用户名: ").strip()
    device_password = input("密码: ").strip()
    device_type = input("设备类型 (cisco/huawei/h3c, 默认cisco): ").strip() or "cisco"

    device_info = {
        'ip': device_ip,
        'username': device_username,
        'password': device_password,
        'type': device_type
    }

    test_connection(device_info)


if __name__ == '__main__':
    try:
        main()
        print("\n")
        input("按回车键退出...")
    except KeyboardInterrupt:
        print("\n\n用户取消测试")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")