"""
对话管理器
负责引导用户对话，收集网络故障信息，生成诊断计划
"""
from ai_engine.api_client import AIClient  # 导入AI客户端


class ChatManager:
    """对话管理器类"""

    def __init__(self, ai_client):
        """
        初始化对话管理器
        :param ai_client: AI客户端实例
        """
        self.ai_client = ai_client      # AI客户端
        self.problem_info = {}          # 收集的问题信息
        self.diagnosis_plan = []        # 诊断计划列表

        # 系统提示词 - 定义AI的角色和行为
        self.system_prompt = """你是一个专业的网络工程师助手，负责自动诊断网络问题。

你的核心能力：
1. 通过3-5个简单问题收集故障信息（避免技术术语）
2. 自动生成Python脚本进行网络测试（ping、traceroute、DNS等）
3. **自动登录网络设备**执行命令收集信息（支持Cisco、华为、H3C、锐捷、Juniper、飞塔）
4. 分析结果并准确定位故障根因

重要：
- 当需要查看设备配置、接口状态、路由表等信息时，使用 type="device" 生成设备登录步骤
- 当需要网络测试时，使用 type="script" 生成Python脚本
- 问题要简单明了，用户容易回答
- 快速定位问题关键点
"""

    def start_conversation(self, user_problem):
        """
        开始对话 - 用户描述问题
        :param user_problem: 用户描述的问题
        :return: AI的首次回复（引导性问题）
        """
        # 构建初始消息
        initial_message = f"用户报告的问题：{user_problem}\n\n请向用户提出第一个关键问题来收集信息。"

        # 调用AI获取回复
        response = self.ai_client.chat(initial_message, self.system_prompt)

        return response

    def continue_conversation(self, user_answer):
        """
        继续对话 - 处理用户回答
        :param user_answer: 用户的回答
        :return: AI的回复（继续问问题或生成诊断计划）
        """
        # 发送用户回答给AI
        response = self.ai_client.chat(user_answer)

        return response

    def generate_diagnosis_plan(self):
        """
        生成诊断计划
        :return: 结构化的诊断计划
        """
        # 请求AI生成诊断计划
        plan_request = """基于以上对话，请生成详细的诊断计划。

请按以下JSON格式返回：
{
    "summary": "问题摘要",
    "steps": [
        {
            "step": 1,
            "description": "步骤描述",
            "type": "script或device",
            "action": "具体操作（script类型填Python任务描述，device类型填设备命令）",
            "expected": "预期结果"
        }
    ]
}

步骤类型说明：
- **type="script"**: 生成Python脚本执行网络测试
  示例: {"type": "script", "action": "ping测试目标IP的连通性", ...}

- **type="device"**: 登录网络设备执行命令
  示例: {"type": "device", "action": "show ip route", ...}
  示例: {"type": "device", "action": "display interface brief", ...}

请根据故障类型选择合适的诊断方式，优先使用设备命令获取准确信息。
"""
        # 获取诊断计划
        plan_response = self.ai_client.chat(plan_request)

        return plan_response

    def ask_for_device_info(self):
        """
        询问设备信息（如果需要登录设备）
        :return: 需要的设备信息列表
        """
        device_request = "根据诊断计划，列出需要登录的网络设备信息（设备IP、类型、用途）。"
        response = self.ai_client.chat(device_request)
        return response

    def clear(self):
        """清空当前会话"""
        self.ai_client.clear_conversation()
        self.problem_info = {}
        self.diagnosis_plan = []