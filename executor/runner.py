"""
Python脚本执行器
负责执行动态生成的Python脚本，捕获输出和错误
"""
import subprocess  # 子进程管理
import sys         # 系统相关
import os          # 操作系统接口


class ScriptRunner:
    """脚本执行器类"""

    def __init__(self):
        """初始化执行器"""
        self.last_output = ""       # 上次执行输出
        self.last_error = ""        # 上次执行错误
        self.last_return_code = 0   # 上次返回码

    def run_script(self, script_path, timeout=60):
        """
        执行Python脚本
        :param script_path: 脚本文件路径
        :param timeout: 超时时间（秒）
        :return: 执行结果字典
        """
        # 检查脚本文件是否存在
        if not os.path.exists(script_path):
            return {
                'success': False,
                'output': '',
                'error': f'脚本文件不存在: {script_path}',
                'return_code': -1
            }

        try:
            # 获取Python解释器路径
            python_exe = sys.executable

            # 执行脚本
            result = subprocess.run(
                [python_exe, script_path],      # 命令和参数
                capture_output=True,             # 捕获输出
                text=True,                       # 文本模式
                timeout=timeout,                 # 超时设置
                encoding='utf-8',                # 编码
                errors='replace'                 # 错误处理
            )

            # 保存执行结果
            self.last_output = result.stdout
            self.last_error = result.stderr
            self.last_return_code = result.returncode

            # 判断是否执行成功
            success = (result.returncode == 0)

            return {
                'success': success,
                'output': result.stdout,
                'error': result.stderr,
                'return_code': result.returncode
            }

        except subprocess.TimeoutExpired:
            # 超时异常
            error_msg = f'脚本执行超时（超过{timeout}秒）'
            self.last_error = error_msg
            return {
                'success': False,
                'output': '',
                'error': error_msg,
                'return_code': -1
            }

        except Exception as e:
            # 其他异常
            error_msg = f'脚本执行异常: {str(e)}'
            self.last_error = error_msg
            return {
                'success': False,
                'output': '',
                'error': error_msg,
                'return_code': -1
            }

    def get_last_result(self):
        """
        获取上次执行结果
        :return: 结果字典
        """
        return {
            'output': self.last_output,
            'error': self.last_error,
            'return_code': self.last_return_code
        }