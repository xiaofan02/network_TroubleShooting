"""
脚本生成器
根据诊断计划，动态生成Python诊断脚本
"""
import os          # 文件操作
import re          # 正则表达式
from datetime import datetime  # 时间处理
from ai_engine.api_client import AIClient  # AI客户端


class ScriptGenerator:
    """脚本生成器类"""

    def __init__(self, ai_client, save_path="./scripts"):
        """
        初始化脚本生成器
        :param ai_client: AI客户端实例
        :param save_path: 脚本保存路径
        """
        self.ai_client = ai_client          # AI客户端
        self.save_path = save_path          # 保存路径
        self.generated_scripts = []         # 已生成脚本列表

        # 确保保存目录存在
        if not os.path.exists(save_path):
            os.makedirs(save_path)

    def generate_script(self, task_description):
        """
        生成诊断脚本
        :param task_description: 任务描述
        :return: 生成的脚本路径
        """
        # 构建生成脚本的提示词
        prompt = f"""请为以下网络诊断任务生成完整的Python脚本：

任务描述：{task_description}

要求：
1. 代码要简洁高效，每行都有中文注释
2. 包含异常处理
3. 输出清晰的诊断结果
4. 只返回Python代码，用```python包裹
5. 不要添加任何解释性文字

请生成脚本：
"""
        # 调用AI生成脚本
        response = self.ai_client.chat(prompt)

        # 提取代码块
        code = self._extract_code(response)

        if code:
            # 保存脚本到文件
            script_path = self._save_script(code, task_description)
            return script_path
        else:
            return None

    def _extract_code(self, response):
        """
        从AI响应中提取Python代码
        :param response: AI响应文本
        :return: 提取的代码
        """
        # 匹配```python和```之间的代码
        pattern = r'```python\n(.*?)```'
        match = re.search(pattern, response, re.DOTALL)

        if match:
            return match.group(1).strip()  # 返回代码内容

        # 如果没有代码块标记，尝试匹配```包裹的内容
        pattern = r'```\n(.*?)```'
        match = re.search(pattern, response, re.DOTALL)

        if match:
            return match.group(1).strip()

        # 如果都没有，返回整个响应（可能AI直接返回了代码）
        return response.strip()

    def _save_script(self, code, description):
        """
        保存脚本到文件
        :param code: Python代码
        :param description: 脚本描述
        :return: 脚本文件路径
        """
        # 生成文件名（使用时间戳）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"diagnosis_{timestamp}.py"
        filepath = os.path.join(self.save_path, filename)

        # 写入文件
        with open(filepath, 'w', encoding='utf-8') as f:
            # 添加文件头注释
            f.write(f'"""\n自动生成的网络诊断脚本\n任务：{description}\n生成时间：{timestamp}\n"""\n\n')
            # 写入代码
            f.write(code)

        # 记录已生成的脚本
        self.generated_scripts.append({
            'path': filepath,
            'description': description,
            'timestamp': timestamp
        })

        return filepath

    def get_generated_scripts(self):
        """
        获取已生成的脚本列表
        :return: 脚本列表
        """
        return self.generated_scripts

    def clear_scripts(self):
        """清空脚本记录（不删除文件）"""
        self.generated_scripts = []