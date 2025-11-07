"""
Flask Web应用 - 网络诊断平台后端
提供Web界面和API接口
"""
from flask import Flask, render_template, request, jsonify, session  # Flask框架
import json          # JSON处理
import os           # 文件操作
import sys          # 系统路径

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入自定义模块
from ai_engine.api_client import AIClient
from chat.manager import ChatManager
from script_gen.generator import ScriptGenerator
from executor.runner import ScriptRunner
from executor.device import DeviceExecutor
from self_heal.debugger import SelfHealer
from routing.protocol_diagnosis import RoutingProtocolDiagnosis

# 创建Flask应用
app = Flask(__name__)
app.secret_key = 'network_troubleshooting_secret_key_2024'  # 会话密钥

# 全局变量（存储用户会话）
user_sessions = {}  # 用户会话字典


def load_config():
    """加载配置文件"""
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_user_session(session_id):
    """
    获取或创建用户会话
    :param session_id: 会话ID
    :return: 会话对象
    """
    if session_id not in user_sessions:
        # 加载配置
        config = load_config()

        # 创建AI客户端
        ai_client = AIClient(
            api_url=config['api']['url'],
            api_key=config['api']['key'],
            model=config['api']['model']
        )

        # 创建各个模块实例
        user_sessions[session_id] = {
            'ai_client': ai_client,
            'chat_manager': ChatManager(ai_client),
            'script_generator': ScriptGenerator(ai_client),
            'script_runner': ScriptRunner(),
            'device_executor': DeviceExecutor(),
            'self_healer': SelfHealer(ai_client),
            'current_script': None,      # 当前脚本路径
            'diagnosis_steps': [],       # 诊断步骤
            'execution_results': []      # 执行结果
        }

    return user_sessions[session_id]


@app.route('/')
def index():
    """主页路由"""
    # 生成会话ID
    if 'session_id' not in session:
        import uuid
        session['session_id'] = str(uuid.uuid4())

    return render_template('index.html')


@app.route('/routing')
def routing():
    """路由协议诊断页面"""
    return render_template('routing.html')


@app.route('/api/start', methods=['POST'])
def start_diagnosis():
    """开始诊断 - 用户提交问题"""
    data = request.json  # 获取JSON数据
    user_problem = data.get('problem', '')  # 用户描述的问题

    # 获取用户会话
    session_id = session.get('session_id')
    user_session = get_user_session(session_id)

    # 开始对话
    chat_manager = user_session['chat_manager']
    response = chat_manager.start_conversation(user_problem)

    return jsonify({
        'success': True,
        'message': response
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """对话接口 - 用户回答问题"""
    data = request.json
    user_answer = data.get('answer', '')

    # 获取用户会话
    session_id = session.get('session_id')
    user_session = get_user_session(session_id)

    # 继续对话
    chat_manager = user_session['chat_manager']
    response = chat_manager.continue_conversation(user_answer)

    return jsonify({
        'success': True,
        'message': response
    })


@app.route('/api/generate_plan', methods=['POST'])
def generate_plan():
    """生成诊断计划"""
    # 获取用户会话
    session_id = session.get('session_id')
    user_session = get_user_session(session_id)

    # 生成诊断计划
    chat_manager = user_session['chat_manager']
    plan = chat_manager.generate_diagnosis_plan()

    return jsonify({
        'success': True,
        'plan': plan
    })


@app.route('/api/execute_script', methods=['POST'])
def execute_script():
    """执行脚本接口"""
    data = request.json
    task_description = data.get('task', '')

    # 获取用户会话
    session_id = session.get('session_id')
    user_session = get_user_session(session_id)

    # 生成脚本
    script_generator = user_session['script_generator']
    script_path = script_generator.generate_script(task_description)

    if not script_path:
        return jsonify({
            'success': False,
            'error': '脚本生成失败'
        })

    # 执行脚本
    script_runner = user_session['script_runner']
    result = script_runner.run_script(script_path)

    # 如果执行失败，尝试自我修复
    if not result['success'] and result['error']:
        self_healer = user_session['self_healer']
        fix_result = self_healer.fix_script(script_path, result['error'])

        if fix_result['success']:
            # 重新执行修复后的脚本
            result = script_runner.run_script(script_path)
            result['fixed'] = True
        else:
            result['fix_failed'] = True

    # 保存执行结果
    user_session['execution_results'].append(result)

    return jsonify(result)


@app.route('/api/device_connect', methods=['POST'])
def device_connect():
    """设备连接接口"""
    data = request.json

    # 获取用户会话
    session_id = session.get('session_id')
    user_session = get_user_session(session_id)

    # 连接设备
    device_executor = user_session['device_executor']
    result = device_executor.connect(
        device_ip=data.get('ip'),
        username=data.get('username'),
        password=data.get('password'),
        device_type=data.get('type', 'cisco')
    )

    return jsonify(result)


@app.route('/api/device_command', methods=['POST'])
def device_command():
    """设备命令执行接口"""
    data = request.json
    command = data.get('command', '')

    # 获取用户会话
    session_id = session.get('session_id')
    user_session = get_user_session(session_id)

    # 执行命令
    device_executor = user_session['device_executor']
    result = device_executor.execute_command(command)

    return jsonify(result)


@app.route('/api/routing/protocols', methods=['GET'])
def get_supported_protocols():
    """获取支持的路由协议列表"""
    protocols = RoutingProtocolDiagnosis.get_supported_protocols()
    return jsonify({
        'success': True,
        'protocols': protocols
    })


@app.route('/api/routing/diagnose', methods=['POST'])
def routing_diagnose():
    """路由协议诊断接口"""
    data = request.json
    devices = data.get('devices', [])
    protocols = data.get('protocols', None)

    if not devices:
        return jsonify({
            'success': False,
            'error': '请提供至少一个设备'
        })

    try:
        # 创建诊断工具
        diagnosis = RoutingProtocolDiagnosis()

        # 运行诊断
        report = diagnosis.run_diagnosis(devices, protocols)

        # 可选：保存报告
        if data.get('save_report', False):
            filename = data.get('report_filename', 'routing_diagnosis_report.txt')
            diagnosis.save_report(report, filename)

        return jsonify({
            'success': True,
            'report': report
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/devices/load_config', methods=['GET'])
def load_devices_config():
    """加载设备配置文件"""
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'devices_config.json')

    if not os.path.exists(config_path):
        return jsonify({
            'success': False,
            'error': '设备配置文件不存在'
        })

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        return jsonify({
            'success': True,
            'config': config
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/devices/save_config', methods=['POST'])
def save_devices_config():
    """保存设备配置文件"""
    data = request.json
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'devices_config.json')

    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return jsonify({
            'success': True,
            'message': '设备配置已保存'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


if __name__ == '__main__':
    # 加载配置
    config = load_config()

    # 启动Flask应用
    app.run(
        host=config['web']['host'],
        port=config['web']['port'],
        debug=config['web']['debug']
    )