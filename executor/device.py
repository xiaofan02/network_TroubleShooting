"""
网络设备登录执行器
支持SSH登录多种网络设备（Cisco、华为、H3C、锐捷、Juniper、飞塔）
"""
from netmiko import ConnectHandler, NetMikoTimeoutException, NetMikoAuthenticationException


class DeviceExecutor:
    """设备执行器类"""

    # 设备类型映射（netmiko支持的类型）
    DEVICE_TYPE_MAP = {
        'cisco': 'cisco_ios',           # Cisco IOS
        'huawei': 'huawei',             # 华为
        'h3c': 'hp_comware',            # H3C (使用HP Comware)
        'ruijie': 'cisco_ios',          # 锐捷（类似Cisco IOS）
        'juniper': 'juniper_junos',     # Juniper
        'fortinet': 'fortinet'          # 飞塔
    }

    def __init__(self):
        """初始化执行器"""
        self.connection = None          # 当前连接
        self.last_output = ""           # 上次命令输出

    def connect(self, device_ip, username, password, device_type='cisco', port=22):
        """
        连接到网络设备
        :param device_ip: 设备IP地址
        :param username: 用户名
        :param password: 密码
        :param device_type: 设备类型
        :param port: SSH端口
        :return: 连接结果
        """
        try:
            # 获取netmiko设备类型
            netmiko_type = self.DEVICE_TYPE_MAP.get(device_type.lower(), 'cisco_ios')

            # 设备连接参数
            device = {
                'device_type': netmiko_type,    # 设备类型
                'ip': device_ip,                # IP地址
                'username': username,           # 用户名
                'password': password,           # 密码
                'port': port,                   # 端口
                'timeout': 30,                  # 连接超时
                'session_timeout': 60           # 会话超时
            }

            # 建立连接
            self.connection = ConnectHandler(**device)

            return {
                'success': True,
                'message': f'成功连接到设备 {device_ip}'
            }

        except NetMikoTimeoutException:
            # 连接超时
            return {
                'success': False,
                'message': f'连接超时: 无法连接到 {device_ip}'
            }

        except NetMikoAuthenticationException:
            # 认证失败
            return {
                'success': False,
                'message': f'认证失败: 用户名或密码错误'
            }

        except Exception as e:
            # 其他异常
            return {
                'success': False,
                'message': f'连接失败: {str(e)}'
            }

    def execute_command(self, command):
        """
        在设备上执行命令
        :param command: 要执行的命令
        :return: 执行结果
        """
        # 检查是否已连接
        if not self.connection:
            return {
                'success': False,
                'output': '',
                'error': '未连接到设备，请先调用connect()'
            }

        try:
            # 执行命令
            output = self.connection.send_command(command)

            # 保存输出
            self.last_output = output

            return {
                'success': True,
                'output': output,
                'error': ''
            }

        except Exception as e:
            # 执行异常
            error_msg = f'命令执行失败: {str(e)}'
            return {
                'success': False,
                'output': '',
                'error': error_msg
            }

    def execute_commands(self, commands):
        """
        批量执行命令
        :param commands: 命令列表
        :return: 执行结果列表
        """
        results = []  # 结果列表

        # 逐条执行命令
        for cmd in commands:
            result = self.execute_command(cmd)
            results.append({
                'command': cmd,
                'result': result
            })

        return results

    def disconnect(self):
        """断开设备连接"""
        if self.connection:
            try:
                self.connection.disconnect()  # 断开连接
                self.connection = None
                return {'success': True, 'message': '已断开连接'}
            except Exception as e:
                return {'success': False, 'message': f'断开连接失败: {str(e)}'}
        else:
            return {'success': False, 'message': '未连接到设备'}

    def is_connected(self):
        """
        检查是否已连接
        :return: 连接状态
        """
        return self.connection is not None