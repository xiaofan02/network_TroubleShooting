"""
自我修复模块
当脚本执行出错时，自动分析错误并修复代码
"""
import os          # 文件操作
import re          # 正则表达式
from ai_engine.api_client import AIClient  # AI客户端


class SelfHealer:
    """自我修复器类"""

    def __init__(self, ai_client, max_retry=3):
        """
        初始化自我修复器
        :param ai_client: AI客户端实例
        :param max_retry: 最大重试次数
        """
        self.ai_client = ai_client      # AI客户端
        self.max_retry = max_retry      # 最大重试次数
        self.fix_history = []           # 修复历史记录

    def fix_script(self, script_path, error_message, retry_count=0):
        """
        修复出错的脚本
        :param script_path: 脚本文件路径
        :param error_message: 错误信息
        :param retry_count: 当前重试次数
        :return: 修复结果
        """
        # 检查是否超过最大重试次数
        if retry_count >= self.max_retry:
            return {
                'success': False,
                'message': f'已达到最大重试次数({self.max_retry})，修复失败',
                'fixed_code': None
            }

        # 读取脚本内容
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                original_code = f.read()
        except Exception as e:
            return {
                'success': False,
                'message': f'读取脚本失败: {str(e)}',
                'fixed_code': None
            }

        # 构建修复提示词
        fix_prompt = f"""以下Python脚本执行时出现错误，请分析并修复：

原始代码：
```python
{original_code}
```

错误信息：
{error_message}

请：
1. 分析错误原因
2. 修复代码
3. 确保代码简洁，每行都有中文注释
4. 只返回修复后的完整代码，用```python包裹
5. 不要添加任何解释

修复后的代码：
"""

        # 调用AI修复代码
        response = self.ai_client.chat(fix_prompt)

        # 提取修复后的代码
        fixed_code = self._extract_code(response)

        if fixed_code:
            # 保存修复后的脚本（覆盖原文件）
            try:
                with open(script_path, 'w', encoding='utf-8') as f:
                    f.write(fixed_code)

                # 记录修复历史
                self.fix_history.append({
                    'script_path': script_path,
                    'error': error_message,
                    'retry_count': retry_count,
                    'success': True
                })

                return {
                    'success': True,
                    'message': f'代码已修复（第{retry_count + 1}次尝试）',
                    'fixed_code': fixed_code
                }

            except Exception as e:
                return {
                    'success': False,
                    'message': f'保存修复后的代码失败: {str(e)}',
                    'fixed_code': fixed_code
                }
        else:
            return {
                'success': False,
                'message': 'AI未能提取修复后的代码',
                'fixed_code': None
            }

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
            return match.group(1).strip()

        # 如果没有python标记，尝试匹配```包裹的内容
        pattern = r'```\n(.*?)```'
        match = re.search(pattern, response, re.DOTALL)

        if match:
            return match.group(1).strip()

        # 都没有则返回None
        return None

    def analyze_error(self, error_message):
        """
        分析错误信息，给出可能的原因
        :param error_message: 错误信息
        :return: 分析结果
        """
        analysis_prompt = f"""请分析以下Python错误信息，给出可能的原因和解决思路：

错误信息：
{error_message}

请简洁回答（3-5句话）：
"""
        # 调用AI分析
        response = self.ai_client.chat(analysis_prompt)
        return response

    def get_fix_history(self):
        """
        获取修复历史记录
        :return: 修复历史列表
        """
        return self.fix_history

    def clear_history(self):
        """清空修复历史"""
        self.fix_history = []