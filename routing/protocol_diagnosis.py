"""
通用路由协议诊断工具
支持多种路由协议：OSPF、BGP、EIGRP、RIP、ISIS、静态路由等
"""
import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from executor.device import DeviceExecutor
from ai_engine.api_client import AIClient


class RoutingProtocolDiagnosis:
    """通用路由协议诊断类"""

    # 支持的路由协议及其诊断命令
    PROTOCOL_COMMANDS = {
        'ospf': {
            'name': 'OSPF',
            'description': 'Open Shortest Path First',
            'commands': [
                'show ip ospf neighbor',
                'show ip ospf',
                'show ip route ospf',
                'show ip ospf interface brief',
                'show ip ospf database',
                'show running-config | section router ospf'
            ]
        },
        'bgp': {
            'name': 'BGP',
            'description': 'Border Gateway Protocol',
            'commands': [
                'show ip bgp summary',
                'show ip bgp',
                'show ip bgp neighbors',
                'show ip route bgp',
                'show running-config | section router bgp'
            ]
        },
        'eigrp': {
            'name': 'EIGRP',
            'description': 'Enhanced Interior Gateway Routing Protocol',
            'commands': [
                'show ip eigrp neighbors',
                'show ip eigrp topology',
                'show ip route eigrp',
                'show ip eigrp interfaces',
                'show running-config | section router eigrp'
            ]
        },
        'rip': {
            'name': 'RIP',
            'description': 'Routing Information Protocol',
            'commands': [
                'show ip rip database',
                'show ip protocols',
                'show ip route rip',
                'show running-config | section router rip'
            ]
        },
        'isis': {
            'name': 'IS-IS',
            'description': 'Intermediate System to Intermediate System',
            'commands': [
                'show isis neighbors',
                'show isis database',
                'show ip route isis',
                'show running-config | section router isis'
            ]
        },
        'static': {
            'name': '静态路由',
            'description': 'Static Routes',
            'commands': [
                'show ip route static',
                'show running-config | include ip route'
            ]
        },
        'all': {
            'name': '全部路由',
            'description': 'All Routing Protocols',
            'commands': [
                'show ip route',
                'show ip protocols',
                'show running-config | section router'
            ]
        }
    }

    def __init__(self, config_path='config.json'):
        """初始化诊断工具"""
        # 加载配置
        config_full_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            config_path
        )
        with open(config_full_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        # 创建AI客户端
        self.ai_client = AIClient(
            api_url=self.config['api']['url'],
            api_key=self.config['api']['key'],
            model=self.config['api']['model']
        )

    @classmethod
    def get_supported_protocols(cls):
        """获取支持的路由协议列表"""
        return {
            protocol: {
                'name': info['name'],
                'description': info['description']
            }
            for protocol, info in cls.PROTOCOL_COMMANDS.items()
        }

    def diagnose_device(self, device_info, protocols=None):
        """
        诊断单个设备
        :param device_info: 设备信息字典 {'ip': '', 'username': '', 'password': '', 'type': ''}
        :param protocols: 要诊断的协议列表，如 ['ospf', 'bgp']。None表示诊断所有协议
        :return: 诊断结果
        """
        device_ip = device_info['ip']
        print(f"\n{'='*60}")
        print(f"正在诊断设备: {device_ip}")
        print(f"{'='*60}")

        # 如果未指定协议，默认诊断所有协议
        if protocols is None:
            protocols = ['all']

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
                'protocols': protocols,
                'commands_output': []
            }

        print(f"✅ 连接成功！")

        # 收集所有要执行的命令
        all_commands = []
        protocol_map = {}  # 记录每个命令属于哪个协议

        for protocol in protocols:
            if protocol not in self.PROTOCOL_COMMANDS:
                print(f"⚠️  警告: 不支持的协议 '{protocol}'，跳过...")
                continue

            protocol_info = self.PROTOCOL_COMMANDS[protocol]
            for cmd in protocol_info['commands']:
                if cmd not in all_commands:
                    all_commands.append(cmd)
                    protocol_map[cmd] = protocol

        # 执行诊断命令
        print(f"\n[2/3] 正在执行诊断命令...")
        print(f"协议: {', '.join([self.PROTOCOL_COMMANDS[p]['name'] for p in protocols if p in self.PROTOCOL_COMMANDS])}")
        print(f"命令数量: {len(all_commands)}")

        commands_output = []

        for i, cmd in enumerate(all_commands, 1):
            print(f"  [{i}/{len(all_commands)}] 执行命令: {cmd}")
            result = executor.execute_command(cmd)

            commands_output.append({
                'command': cmd,
                'protocol': protocol_map.get(cmd, 'unknown'),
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
            'protocols': protocols,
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
        print("提示：如果API超时，请检查网络连接或稍后再试...")

        ai_response = self.ai_client.chat(
            message=analysis_prompt,
            system_prompt="你是一个专业的网络工程师，擅长诊断各种路由协议问题（OSPF、BGP、EIGRP、RIP、ISIS等）。请仔细分析设备输出，找出问题并提供解决方案。"
        )

        return ai_response

    def _build_analysis_prompt(self, diagnosis_results):
        """构建AI分析提示词"""
        prompt = "请分析以下路由协议诊断结果，找出问题并提供解决方案：\n\n"

        for result in diagnosis_results:
            if not result['success']:
                prompt += f"## 设备: {result['device']}\n"
                prompt += f"**连接失败**: {result['error']}\n\n"
                continue

            protocols_str = ', '.join([self.PROTOCOL_COMMANDS[p]['name'] for p in result['protocols'] if p in self.PROTOCOL_COMMANDS])
            prompt += f"## 设备: {result['device']}\n"
            prompt += f"**诊断协议**: {protocols_str}\n\n"

            for cmd_result in result['commands_output']:
                prompt += f"### 命令: `{cmd_result['command']}`\n"
                prompt += f"**协议**: {cmd_result.get('protocol', 'unknown')}\n"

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

    def run_diagnosis(self, devices, protocols=None):
        """
        运行完整诊断流程
        :param devices: 设备列表
        :param protocols: 要诊断的协议列表，None表示诊断所有协议
        :return: 诊断报告
        """
        print("\n" + "="*60)
        print("🚀 路由协议自动诊断工具")
        print("="*60)
        print(f"诊断设备数量: {len(devices)}")
        if protocols:
            protocol_names = [self.PROTOCOL_COMMANDS[p]['name'] for p in protocols if p in self.PROTOCOL_COMMANDS]
            print(f"诊断协议: {', '.join(protocol_names)}")
        else:
            print(f"诊断协议: 全部")
        print("="*60)

        # 诊断所有设备
        all_results = []
        for i, device in enumerate(devices, 1):
            print(f"\n处理设备 {i}/{len(devices)}")
            result = self.diagnose_device(device, protocols)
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

    def save_report(self, report, filename='routing_diagnosis_report.txt'):
        """
        保存诊断报告到文件
        :param report: 诊断报告
        :param filename: 文件名
        """
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("路由协议自动诊断报告\n")
            f.write("="*60 + "\n\n")

            # 写入原始诊断数据
            f.write("## 原始诊断数据\n\n")
            for result in report['diagnosis_results']:
                f.write(f"### 设备: {result['device']}\n")

                if not result['success']:
                    f.write(f"连接失败: {result['error']}\n\n")
                    continue

                protocols_str = ', '.join([self.PROTOCOL_COMMANDS[p]['name'] for p in result.get('protocols', []) if p in self.PROTOCOL_COMMANDS])
                f.write(f"**诊断协议**: {protocols_str}\n\n")

                for cmd_result in result['commands_output']:
                    f.write(f"\n命令: {cmd_result['command']}\n")
                    f.write(f"协议: {cmd_result.get('protocol', 'unknown')}\n")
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