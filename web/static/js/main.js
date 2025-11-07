/**
 * AI网络诊断平台 - 前端交互脚本（增强版）
 * 支持自动登录设备进行诊断
 */

// 全局状态
let conversationStarted = false;  // 对话是否已开始
let planGenerated = false;        // 诊断计划是否已生成
let diagnosisSteps = [];          // 诊断步骤列表
let devicesList = [];             // 设备列表
let deviceCount = 0;              // 设备计数器

// DOM元素
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const chatMessages = document.getElementById('chatMessages');
const currentStatus = document.getElementById('currentStatus');
const diagnosisStepsDiv = document.getElementById('diagnosisSteps');
const executionResults = document.getElementById('executionResults');
const generatePlanBtn = document.getElementById('generatePlanBtn');
const executePlanBtn = document.getElementById('executePlanBtn');
const clearBtn = document.getElementById('clearBtn');
const loading = document.getElementById('loading');
const deviceModal = document.getElementById('deviceModal');
const devicesListDiv = document.getElementById('devicesList');
const addDeviceBtn = document.getElementById('addDeviceBtn');
const saveDevicesBtn = document.getElementById('saveDevicesBtn');
const cancelBtn = document.getElementById('cancelBtn');
const closeModal = document.getElementById('closeModal');

/**
 * 显示加载动画
 */
function showLoading() {
    loading.style.display = 'flex';
}

/**
 * 隐藏加载动画
 */
function hideLoading() {
    loading.style.display = 'none';
}

/**
 * 添加消息到聊天区
 * @param {string} content - 消息内容
 * @param {string} type - 消息类型：user/assistant/system
 */
function addMessage(content, type = 'assistant') {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = formatMessage(content);

    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);

    // 滚动到底部
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * 格式化消息内容（支持换行）
 * @param {string} text - 原始文本
 * @returns {string} - 格式化后的HTML
 */
function formatMessage(text) {
    return text.replace(/\n/g, '<br>');
}

/**
 * 更新状态显示
 * @param {string} status - 状态文本
 * @param {string} badge - 徽章类型：waiting/running/success/error
 */
function updateStatus(status, badge = 'waiting') {
    currentStatus.innerHTML = `<span class="status-badge ${badge}">${status}</span>`;
}

/**
 * 发送消息
 */
async function sendMessage() {
    const message = userInput.value.trim();

    if (!message) {
        alert('请输入内容');
        return;
    }

    // 添加用户消息
    addMessage(message, 'user');
    userInput.value = '';

    // 显示加载
    showLoading();

    try {
        let response;

        if (!conversationStarted) {
            // 第一次发送 - 开始诊断
            response = await fetch('/api/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ problem: message })
            });
            conversationStarted = true;
            updateStatus('对话中', 'running');
            generatePlanBtn.disabled = false;  // 启用生成计划按钮
        } else {
            // 继续对话
            response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ answer: message })
            });
        }

        const data = await response.json();

        if (data.success) {
            // 添加AI回复
            addMessage(data.message, 'assistant');
        } else {
            addMessage('抱歉，发生了错误：' + (data.error || '未知错误'), 'system');
        }

    } catch (error) {
        addMessage('网络错误：' + error.message, 'system');
    } finally {
        hideLoading();
    }
}

/**
 * 生成诊断计划
 */
async function generatePlan() {
    showLoading();
    updateStatus('生成诊断计划中', 'running');

    try {
        const response = await fetch('/api/generate_plan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const data = await response.json();

        if (data.success) {
            addMessage('✅ 诊断计划已生成！', 'system');
            addMessage(data.plan, 'assistant');

            // 解析诊断计划（尝试从JSON中提取）
            try {
                const planJson = extractJSON(data.plan);
                if (planJson && planJson.steps) {
                    diagnosisSteps = planJson.steps;
                    displayDiagnosisSteps(planJson.steps);
                    planGenerated = true;

                    // 检查是否需要设备登录
                    const needsDevice = diagnosisSteps.some(step => step.type === 'device');
                    if (needsDevice) {
                        // 显示设备信息收集弹窗
                        addMessage('📡 检测到需要登录网络设备，请配置设备信息', 'system');
                        showDeviceModal();
                    } else {
                        // 直接启用执行按钮
                        executePlanBtn.disabled = false;
                        updateStatus('计划已生成', 'success');
                    }
                }
            } catch (e) {
                // 如果无法解析JSON，仍然启用执行
                addMessage('提示：诊断计划已生成，点击"开始执行诊断"继续', 'system');
                executePlanBtn.disabled = false;
                updateStatus('计划已生成', 'success');
            }

        } else {
            addMessage('❌ 生成计划失败', 'system');
            updateStatus('错误', 'error');
        }

    } catch (error) {
        addMessage('生成计划时发生错误：' + error.message, 'system');
        updateStatus('错误', 'error');
    } finally {
        hideLoading();
    }
}

/**
 * 从文本中提取JSON对象
 * @param {string} text - 包含JSON的文本
 * @returns {object|null} - 解析的JSON对象
 */
function extractJSON(text) {
    const jsonMatch = text.match(/\{[\s\S]*\}/);
    if (jsonMatch) {
        return JSON.parse(jsonMatch[0]);
    }
    return null;
}

/**
 * 显示诊断步骤
 * @param {array} steps - 步骤数组
 */
function displayDiagnosisSteps(steps) {
    diagnosisStepsDiv.innerHTML = '';

    steps.forEach((step, index) => {
        const stepDiv = document.createElement('div');
        stepDiv.className = 'step-item';
        stepDiv.innerHTML = `
            <strong>步骤 ${step.step || index + 1}:</strong> ${step.description}<br>
            <small>类型: ${step.type === 'device' ? '🔌 设备命令' : '📜 脚本执行'} | 操作: ${step.action}</small>
        `;
        diagnosisStepsDiv.appendChild(stepDiv);
    });
}

/**
 * 显示设备信息收集弹窗
 */
function showDeviceModal() {
    deviceModal.style.display = 'flex';
    // 默认添加一个设备表单
    if (devicesListDiv.children.length === 0) {
        addDeviceForm();
    }
}

/**
 * 隐藏设备信息弹窗
 */
function hideDeviceModal() {
    deviceModal.style.display = 'none';
}

/**
 * 添加设备表单
 */
function addDeviceForm() {
    deviceCount++;
    const formDiv = document.createElement('div');
    formDiv.className = 'device-form';
    formDiv.id = `device-${deviceCount}`;
    formDiv.innerHTML = `
        <div class="device-form-header">
            <h4>📡 设备 #${deviceCount}</h4>
            <button class="remove-device-btn" onclick="removeDevice(${deviceCount})">删除</button>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>设备IP地址 *</label>
                <input type="text" id="ip-${deviceCount}" placeholder="例如：192.168.1.1" required>
            </div>
            <div class="form-group">
                <label>设备类型 *</label>
                <select id="type-${deviceCount}">
                    <option value="cisco">Cisco</option>
                    <option value="huawei">华为 (Huawei)</option>
                    <option value="h3c">H3C</option>
                    <option value="ruijie">锐捷 (Ruijie)</option>
                    <option value="juniper">Juniper</option>
                    <option value="fortinet">飞塔 (Fortinet)</option>
                </select>
            </div>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>用户名 *</label>
                <input type="text" id="username-${deviceCount}" placeholder="设备登录用户名" value="admin">
            </div>
            <div class="form-group">
                <label>密码 *</label>
                <input type="password" id="password-${deviceCount}" placeholder="设备登录密码">
            </div>
        </div>
        <div class="form-group">
            <label>设备描述（可选）</label>
            <input type="text" id="desc-${deviceCount}" placeholder="例如：核心交换机、出口路由器等">
        </div>
    `;
    devicesListDiv.appendChild(formDiv);
}

/**
 * 删除设备表单
 * @param {number} id - 设备ID
 */
function removeDevice(id) {
    const deviceForm = document.getElementById(`device-${id}`);
    if (deviceForm) {
        deviceForm.remove();
    }
}

/**
 * 保存设备并开始诊断
 */
function saveDevices() {
    // 收集所有设备信息
    devicesList = [];
    const deviceForms = devicesListDiv.querySelectorAll('.device-form');

    for (let form of deviceForms) {
        const id = form.id.split('-')[1];
        const ip = document.getElementById(`ip-${id}`).value.trim();
        const type = document.getElementById(`type-${id}`).value;
        const username = document.getElementById(`username-${id}`).value.trim();
        const password = document.getElementById(`password-${id}`).value;
        const desc = document.getElementById(`desc-${id}`).value.trim();

        // 验证必填项
        if (!ip || !username || !password) {
            alert(`设备 #${id} 的IP、用户名和密码为必填项！`);
            return;
        }

        devicesList.push({
            ip, type, username, password, desc: desc || `设备${id}`
        });
    }

    if (devicesList.length === 0) {
        alert('请至少添加一个设备！');
        return;
    }

    // 隐藏弹窗
    hideDeviceModal();

    // 显示成功消息
    addMessage(`✅ 已添加 ${devicesList.length} 个设备，准备开始诊断`, 'system');
    devicesList.forEach((dev, idx) => {
        addMessage(`   ${idx + 1}. ${dev.desc} (${dev.ip}) - ${dev.type}`, 'system');
    });

    // 启用执行按钮
    executePlanBtn.disabled = false;
    updateStatus('准备就绪', 'success');
}

/**
 * 执行诊断计划（增强版 - 支持设备登录）
 */
async function executePlan() {
    if (diagnosisSteps.length === 0) {
        addMessage('没有可执行的诊断步骤', 'system');
        return;
    }

    updateStatus('执行诊断中', 'running');
    executionResults.innerHTML = '<p class="empty-tip">执行中...</p>';

    // 逐步执行诊断
    for (let i = 0; i < diagnosisSteps.length; i++) {
        const step = diagnosisSteps[i];

        addMessage(`🔄 正在执行步骤 ${step.step}: ${step.description}`, 'system');

        if (step.type === 'script') {
            // 执行脚本类型的步骤
            await executeScriptStep(step);
        } else if (step.type === 'device') {
            // 执行设备命令类型的步骤
            await executeDeviceStep(step);
        }

        // 标记步骤为已完成
        markStepCompleted(i);

        // 延迟一下，避免太快
        await sleep(500);
    }

    updateStatus('诊断完成', 'success');
    addMessage('🎉 所有诊断步骤已执行完成！', 'system');
}

/**
 * 执行脚本步骤
 * @param {object} step - 步骤对象
 */
async function executeScriptStep(step) {
    showLoading();

    try {
        const response = await fetch('/api/execute_script', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ task: step.description + ' - ' + step.action })
        });

        const data = await response.json();

        // 显示执行结果
        displayExecutionResult(step.description, data);

        if (data.success) {
            addMessage(`✅ 步骤执行成功\n输出：${data.output.substring(0, 200)}...`, 'system');
        } else {
            addMessage(`❌ 步骤执行失败\n错误：${data.error}`, 'system');
            if (data.fixed) {
                addMessage('✨ 代码已自动修复并重新执行', 'system');
            }
        }

    } catch (error) {
        addMessage(`执行步骤时发生错误：${error.message}`, 'system');
    } finally {
        hideLoading();
    }
}

/**
 * 执行设备命令步骤
 * @param {object} step - 步骤对象
 */
async function executeDeviceStep(step) {
    if (devicesList.length === 0) {
        addMessage('⚠️ 未配置设备信息，跳过设备命令步骤', 'system');
        return;
    }

    // 对每个设备执行命令
    for (let device of devicesList) {
        addMessage(`📡 连接到设备: ${device.desc} (${device.ip})`, 'system');
        showLoading();

        try {
            // 连接设备
            const connectResp = await fetch('/api/device_connect', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(device)
            });

            const connectData = await connectResp.json();

            if (!connectData.success) {
                addMessage(`❌ 连接失败: ${connectData.message}`, 'system');
                continue;
            }

            addMessage(`✅ 已连接到 ${device.ip}`, 'system');

            // 执行命令（从步骤中提取命令）
            const command = step.action;
            addMessage(`🔧 执行命令: ${command}`, 'system');

            const cmdResp = await fetch('/api/device_command', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ command })
            });

            const cmdData = await cmdResp.json();

            if (cmdData.success) {
                addMessage(`📄 命令输出:\n${cmdData.output.substring(0, 500)}`, 'system');
                displayExecutionResult(`${device.desc}: ${command}`, { success: true, output: cmdData.output });
            } else {
                addMessage(`❌ 命令执行失败: ${cmdData.error}`, 'system');
                displayExecutionResult(`${device.desc}: ${command}`, { success: false, error: cmdData.error });
            }

        } catch (error) {
            addMessage(`设备操作错误：${error.message}`, 'system');
        } finally {
            hideLoading();
        }
    }
}

/**
 * 显示执行结果
 * @param {string} stepDesc - 步骤描述
 * @param {object} result - 执行结果
 */
function displayExecutionResult(stepDesc, result) {
    if (executionResults.querySelector('.empty-tip')) {
        executionResults.innerHTML = '';
    }

    const resultDiv = document.createElement('div');
    resultDiv.className = `result-item ${result.success ? 'success' : 'error'}`;
    resultDiv.innerHTML = `
        <strong>${stepDesc}</strong><br>
        <small>状态: ${result.success ? '✅ 成功' : '❌ 失败'}</small>
    `;
    executionResults.appendChild(resultDiv);
}

/**
 * 标记步骤为已完成
 * @param {number} index - 步骤索引
 */
function markStepCompleted(index) {
    const stepItems = diagnosisStepsDiv.querySelectorAll('.step-item');
    if (stepItems[index]) {
        stepItems[index].classList.add('completed');
    }
}

/**
 * 延迟函数
 * @param {number} ms - 毫秒数
 */
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

/**
 * 清空会话
 */
function clearSession() {
    if (confirm('确定要清空当前会话吗？')) {
        // 清空聊天记录（保留系统欢迎消息）
        chatMessages.innerHTML = `
            <div class="message system">
                <div class="message-content">
                    <p>您好！我是AI网络诊断助手。</p>
                    <p>请描述您遇到的网络问题，我会帮您快速定位并解决。</p>
                </div>
            </div>
        `;

        // 重置状态
        conversationStarted = false;
        planGenerated = false;
        diagnosisSteps = [];
        devicesList = [];
        deviceCount = 0;

        // 重置UI
        updateStatus('等待中', 'waiting');
        diagnosisStepsDiv.innerHTML = '<p class="empty-tip">等待生成诊断计划...</p>';
        executionResults.innerHTML = '<p class="empty-tip">等待执行...</p>';
        generatePlanBtn.disabled = true;
        executePlanBtn.disabled = true;
        userInput.value = '';
        devicesListDiv.innerHTML = '';
    }
}

// 事件监听
sendBtn.addEventListener('click', sendMessage);

// 回车发送消息
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

generatePlanBtn.addEventListener('click', generatePlan);
executePlanBtn.addEventListener('click', executePlan);
clearBtn.addEventListener('click', clearSession);

// 设备管理按钮
addDeviceBtn.addEventListener('click', addDeviceForm);
saveDevicesBtn.addEventListener('click', saveDevices);
cancelBtn.addEventListener('click', hideDeviceModal);
closeModal.addEventListener('click', hideDeviceModal);

// 点击模态框外部关闭
deviceModal.addEventListener('click', (e) => {
    if (e.target === deviceModal) {
        hideDeviceModal();
    }
});

// 页面加载完成
console.log('AI网络诊断平台已加载 - 增强版（支持自动设备登录）');