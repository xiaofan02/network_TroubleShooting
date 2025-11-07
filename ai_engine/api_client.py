"""
AI引擎 - 第三方API客户端
负责与AI API通信，发送请求并获取响应
"""
import requests  # HTTP请求库
import json      # JSON处理
import time      # 时间处理


class AIClient:
    """AI API客户端类"""

    def __init__(self, api_url, api_key, model="gpt-4"):
        """
        初始化AI客户端
        :param api_url: API地址
        :param api_key: API密钥
        :param model: 使用的模型名称
        """
        self.api_url = api_url      # 保存API地址
        self.api_key = api_key      # 保存API密钥
        self.model = model          # 保存模型名称
        self.conversation = []      # 对话历史记录

    def chat(self, message, system_prompt=None, max_retries=3):
        """
        发送消息到AI并获取回复
        :param message: 用户消息
        :param system_prompt: 系统提示词（可选）
        :param max_retries: 最大重试次数（默认3次）
        :return: AI的回复文本
        """
        # 构建消息列表
        messages = []

        # 如果有系统提示词，添加到消息列表首位
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # 添加历史对话
        messages.extend(self.conversation)

        # 添加当前用户消息
        messages.append({"role": "user", "content": message})

        # 重试逻辑
        for attempt in range(max_retries):
            try:
                # 构建请求体
                payload = {
                    "model": self.model,        # 模型名称
                    "messages": messages,        # 消息列表
                    "temperature": 0.7           # 温度参数（控制创造性）
                }

                # 构建请求头
                headers = {
                    "Content-Type": "application/json",      # JSON格式
                    "Authorization": f"Bearer {self.api_key}"  # 认证信息
                }

                # 发送POST请求到API
                # 使用元组设置分别的连接超时和读取超时: (连接超时, 读取超时)
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=(15, 300)  # 15秒连接超时, 300秒读取超时
                )

                # 检查响应状态
                response.raise_for_status()

                # 解析响应JSON
                result = response.json()

                # 提取AI回复内容
                ai_reply = result['choices'][0]['message']['content']

                # 保存对话历史
                self.conversation.append({"role": "user", "content": message})
                self.conversation.append({"role": "assistant", "content": ai_reply})

                # 返回AI回复
                return ai_reply

            except requests.exceptions.Timeout as e:
                # 超时异常处理 - 支持重试
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # 指数退避: 1秒, 2秒, 4秒...
                    print(f"请求超时，{wait_time}秒后重试... (尝试 {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    return f"API请求超时: 已重试{max_retries}次仍然失败。请检查网络连接或API服务状态，建议稍后再试。"

            except requests.exceptions.RequestException as e:
                # 其他网络请求异常处理 - 也支持重试
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"请求失败: {str(e)}，{wait_time}秒后重试... (尝试 {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    return f"API请求失败: {str(e)}"

            except (KeyError, IndexError) as e:
                # JSON解析异常处理 - 不重试，因为这是API响应格式问题
                return f"API响应格式错误: {str(e)}"

    def clear_conversation(self):
        """清空对话历史"""
        self.conversation = []

    def get_conversation_history(self):
        """
        获取对话历史
        :return: 对话历史列表
        """
        return self.conversation