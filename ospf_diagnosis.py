"""
自动OSPF诊断工具
自动登录设备，执行OSPF检查命令，并使用AI分析结果
"""
import json
import sys
import os
from executor.device import DeviceExecutor
from ai_engine.api_client import AIClient


class OSPFDiagnosis:
    """OSPF自动诊断类"""

    def __init__(self, config_path='config.json'):
        """初始化诊断工具"""
        # 加载配置
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        # 创建AI客户端
        self.ai_client = AIClient(
            api_url=self.config['api']['url'],
            api_key=self.config['api']['key'],
            model=self.config['api']['model']
        )

        # OSPF诊断命令列表
        self.ospf_commands = [
            'show ip ospf neighbor',
            'show ip ospf',
            'show ip route ospf',
            'show ip ospf interface brief',
            'show ip ospf database',
            'show running-config | section router ospf'
        ]

    def diagnose_device(self, device_info):
        """
        诊断单个设备
        :param device_info: 设备信息字典 {'ip': '', 'username': '', 'password': '', 'type': ''}
        :return: 诊断结果
        """
        device_ip = device_info['ip']
        print(f"\n{'='*60}")
        print(f"正在诊断设备: {device_ip}")
        print(f"{'='*60}")

        # 创建设备执行器
        executor = DeviceExecutor()

        # 连接设备
        print(f"[1/3] 正在连接设备 {device_ip}...")
        connect_result = executor.connect(
            device_ip=device_info['ip'],
            username=device_info['username'],
            password=device_info['password'],
            device_type=device_info.get('type', 'cisco')
        )

        if not connect_result['success']:
            print(f"❌ 连接失败: {connect_result['message']}")
            return {
                'device': device_ip,
                'success': False,
                'error': connect_result['message'],
                'commands_output': []
            }

        print(f"✅ 连接成功！")

        # 执行OSPF诊断命令
        print(f"\n[2/3] 正在执行OSPF诊断命令...")
        commands_output = []

        for i, cmd in enumerate(self.ospf_commands, 1):
            print(f"  [{i}/{len(self.ospf_commands)}] 执行命令: {cmd}")
            result = executor.execute_command(cmd)

            commands_output.append({
                'command': cmd,
                'success': result['success'],
                'output': result['output'],
                'error': result['error']
            })

            if result['success']:
                print(f"      ✓ 命令执行成功")
            else:
                print(f"      ✗ 命令执行失败: {result['error']}")

        # 断开连接
        executor.disconnect()
        print(f"✅ 已断开连接")

        return {
            'device': device_ip,
            'success': True,
            'commands_output': commands_output
        }

    def analyze_results(self, diagnosis_results):
        """
        使用AI分析诊断结果
        :param diagnosis_results: 所有设备的诊断结果列表
        :return: AI分析报告
        """
        print(f"\n{'='*60}")
        print("正在使用AI分析诊断结果...")
        print(f"{'='*60}\n")

        # 构建分析提示词
        analysis_prompt = self._build_analysis_prompt(diagnosis_results)

        # 发送给AI分析
        print("正在调用AI分析引擎...")
        ai_response = self.ai_client.chat(
            message=analysis_prompt,
            system_prompt="你是一个专业的网络工程师，擅长诊断OSPF路由协议问题。请仔细分析设备输出，找出问题并提供解决方案。"
        )

        return ai_response

    def _build_analysis_prompt(self, diagnosis_results):
        """构建AI分析提示词"""
        prompt = "请分析以下OSPF诊断结果，找出问题并提供解决方案：\n\n"

        for result in diagnosis_results:
            if not result['success']:
                prompt += f"## 设备: {result['device']}\n"
                prompt += f"**连接失败**: {result['error']}\n\n"
                continue

            prompt += f"## 设备: {result['device']}\n\n"

            for cmd_result in result['commands_output']:
                prompt += f"### 命令: `{cmd_result['command']}`\n"

                if cmd_result['success']:
                    prompt += "```\n"
                    prompt += cmd_result['output']
                    prompt += "\n```\n\n"
                else:
                    prompt += f"**执行失败**: {cmd_result['error']}\n\n"

        prompt += "\n请提供：\n"
        prompt += "1. **问题诊断**：发现了哪些问题？\n"
        prompt += "2. **根本原因**：问题的根本原因是什么？\n"
        prompt += "3. **解决方案**：具体的解决步骤（包括配置命令）\n"
        prompt += "4. **验证方法**：如何验证问题已解决？\n"

        return prompt

    def run_diagnosis(self, devices):
        """
        运行完整诊断流程
        :param devices: 设备列表
        :return: 诊断报告
        """
        print("\n" + "="*60)
        print("🚀 OSPF自动诊断工具")
        print("="*60)
        print(f"诊断设备数量: {len(devices)}")
        print("="*60)

        # 诊断所有设备
        all_results = []
        for i, device in enumerate(devices, 1):
            print(f"\n处理设备 {i}/{len(devices)}")
            result = self.diagnose_device(device)
            all_results.append(result)

        # AI分析
        analysis_report = self.analyze_results(all_results)

        # 显示分析报告
        print("\n" + "="*60)
        print("📊 AI诊断报告")
        print("="*60)
        print(analysis_report)
        print("="*60)

        return {
            'diagnosis_results': all_results,
            'analysis_report': analysis_report
        }

    def save_report(self, report, filename='ospf_diagnosis_report.txt'):
        """
        保存诊断报告到文件
        :param report: 诊断报告
        :param filename: 文件名
        """
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("OSPF自动诊断报告\n")
            f.write("="*60 + "\n\n")

            # 写入原始诊断数据
            f.write("## 原始诊断数据\n\n")
            for result in report['diagnosis_results']:
                f.write(f"### 设备: {result['device']}\n")

                if not result['success']:
                    f.write(f"连接失败: {result['error']}\n\n")
                    continue

                for cmd_result in result['commands_output']:
                    f.write(f"\n命令: {cmd_result['command']}\n")
                    f.write("-" * 40 + "\n")
                    if cmd_result['success']:
                        f.write(cmd_result['output'])
                    else:
                        f.write(f"执行失败: {cmd_result['error']}")
                    f.write("\n\n")

            # 写入AI分析报告
            f.write("\n" + "="*60 + "\n")
            f.write("## AI分析报告\n")
            f.write("="*60 + "\n\n")
            f.write(report['analysis_report'])

        print(f"\n✅ 诊断报告已保存到: {filename}")


def main():
    """主函数"""
    # 设备列表（可以从命令行参数、配置文件或交互式输入获取）
    devices = []

    print("="*60)
    print("🔧 OSPF自动诊断工具 - 设备配置")
    print("="*60)

    # 询问用户要诊断几台设备
    while True:
        try:
            device_count = int(input("\n请输入要诊断的设备数量: "))
            if device_count > 0:
                break
            else:
                print("❌ 请输入大于0的数字")
        except ValueError:
            print("❌ 请输入有效的数字")

    # 收集每台设备的信息
    for i in range(device_count):
        print(f"\n--- 设备 {i+1}/{device_count} ---")

        device_ip = input("设备IP地址: ").strip()
        device_username = input("用户名 (默认: admin): ").strip() or "admin"
        device_password = input("密码: ").strip()
        device_type = input("设备类型 (cisco/huawei/h3c/ruijie, 默认: cisco): ").strip() or "cisco"

        devices.append({
            'ip': device_ip,
            'username': device_username,
            'password': device_password,
            'type': device_type
        })

    # 确认信息
    print("\n" + "="*60)
    print("📋 设备列表:")
    for i, device in enumerate(devices, 1):
        print(f"  {i}. {device['ip']} ({device['type']}) - {device['username']}")
    print("="*60)

    confirm = input("\n是否开始诊断？(y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消诊断。")
        return

    # 创建诊断工具并运行
    try:
        diagnosis_tool = OSPFDiagnosis()
        report = diagnosis_tool.run_diagnosis(devices)

        # 保存报告
        save_report = input("\n是否保存诊断报告到文件？(y/n): ").strip().lower()
        if save_report == 'y':
            filename = input("文件名 (默认: ospf_diagnosis_report.txt): ").strip() or "ospf_diagnosis_report.txt"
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