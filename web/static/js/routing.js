/**
 * 路由协议诊断 - 前端脚本
 */

// 全局状态
let supportedProtocols = {};
let selectedProtocols = [];
let devicesList = [];
let deviceCount = 0;
let diagnosisReport = null;

// DOM元素
const protocolGrid = document.getElementById('protocolGrid');
const devicesListDiv = document.getElementById('devicesList');
const addMoreDeviceBtn = document.getElementById('addMoreDeviceBtn');
const currentStatus = document.getElementById('currentStatus');
const progressInfo = document.getElementById('progressInfo');
const analysisReport = document.getElementById('analysisReport');
const fullReportSection = document.getElementById('fullReportSection');
const fullReport = document.getElementById('fullReport');
const loading = document.getElementById('loading');
const loadingText = document.getElementById('loadingText');

/**
 * 显示加载动画
 */
function showLoading(text = '正在处理...') {
    loadingText.textContent = text;
    loading.style.display = 'flex';
}

/**
 * 隐藏加载动画
 */
function hideLoading() {
    loading.style.display = 'none';
}

/**
 * 更新状态显示
 */
function updateStatus(status, badge = 'waiting') {
    currentStatus.innerHTML = `<span class="status-badge ${badge}">${status}</span>`;
}

/**
 * 加载支持的路由协议
 */
async function loadProtocols() {
    try {
        const response = await fetch('/api/routing/protocols');
        const data = await response.json();

        if (data.success) {
            supportedProtocols = data.protocols;
            displayProtocols();
        } else {
            alert('加载协议列表失败');
        }
    } catch (error) {
        console.error('加载协议失败:', error);
        alert('加载协议列表时发生错误');
    }
}

/**
 * 显示协议选择器
 */
function displayProtocols() {
    protocolGrid.innerHTML = '';

    for (const [key, protocol] of Object.entries(supportedProtocols)) {
        const optionDiv = document.createElement('div');
        optionDiv.className = 'protocol-option';
        optionDiv.innerHTML = `
            <label style="display: flex; align-items: center; cursor: pointer;">
                <input type="checkbox" value="${key}" onchange="toggleProtocol('${key}')">
                <div>
                    <strong>${protocol.name}</strong><br>
                    <small style="color: #666;">${protocol.description}</small>
                </div>
            </label>
        `;
        protocolGrid.appendChild(optionDiv);
    }
}

/**
 * 切换协议选择
 */
function toggleProtocol(protocolKey) {
    const checkbox = protocolGrid.querySelector(`input[value="${protocolKey}"]`);
    const optionDiv = checkbox.closest('.protocol-option');

    if (checkbox.checked) {
        selectedProtocols.push(protocolKey);
        optionDiv.classList.add('selected');
    } else {
        selectedProtocols = selectedProtocols.filter(p => p !== protocolKey);
        optionDiv.classList.remove('selected');
    }

    console.log('Selected protocols:', selectedProtocols);
}

/**
 * 加载设备配置文件
 */
async function loadDevicesConfig() {
    showLoading('加载设备配置...');

    try {
        const response = await fetch('/api/devices/load_config');
        const data = await response.json();

        hideLoading();

        if (data.success && data.config.devices) {
            devicesList = data.config.devices;
            displayLoadedDevices();
            updateStatus('设备配置已加载', 'success');
        } else {
            alert('设备配置文件不存在或格式错误');
        }
    } catch (error) {
        hideLoading();
        console.error('加载设备配置失败:', error);
        alert('加载设备配置时发生错误');
    }
}

/**
 * 显示已加载的设备
 */
function displayLoadedDevices() {
    devicesListDiv.innerHTML = '';
    deviceCount = 0;

    devicesList.forEach((device, index) => {
        deviceCount++;
        const deviceDiv = document.createElement('div');
        deviceDiv.className = 'device-form';
        deviceDiv.style.marginBottom = '15px';
        deviceDiv.style.padding = '15px';
        deviceDiv.style.background = '#e8f5e9';
        deviceDiv.style.border = '1px solid #4CAF50';
        deviceDiv.style.borderRadius = '5px';

        deviceDiv.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <strong>📡 ${device.description || device.desc || `设备${index + 1}`}</strong><br>
                    <small>IP: ${device.ip} | 类型: ${device.type} | 用户: ${device.username}</small>
                </div>
                <button class="remove-device-btn" onclick="removeLoadedDevice(${index})" style="background: #f44336; color: white; border: none; padding: 5px 10px; border-radius: 3px; cursor: pointer;">删除</button>
            </div>
        `;
        devicesListDiv.appendChild(deviceDiv);
    });

    addMoreDeviceBtn.style.display = 'block';
    updateStatus('已加载 ' + devicesList.length + ' 台设备', 'success');
}

/**
 * 删除已加载的设备
 */
function removeLoadedDevice(index) {
    devicesList.splice(index, 1);
    displayLoadedDevices();
}

/**
 * 添加设备表单（手动输入）
 */
function addDeviceForm() {
    deviceCount++;
    const formDiv = document.createElement('div');
    formDiv.className = 'device-form';
    formDiv.id = `device-${deviceCount}`;
    formDiv.style.marginBottom = '15px';
    formDiv.style.padding = '15px';
    formDiv.style.background = '#f8f9fa';
    formDiv.style.border = '1px solid #ddd';
    formDiv.style.borderRadius = '5px';

    formDiv.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <h4 style="margin: 0;">📡 设备 #${deviceCount}</h4>
            <button class="remove-device-btn" onclick="removeDevice(${deviceCount})" style="background: #f44336; color: white; border: none; padding: 5px 10px; border-radius: 3px; cursor: pointer;">删除</button>
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px;">
            <div>
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">设备IP *</label>
                <input type="text" id="ip-${deviceCount}" placeholder="192.168.1.1" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
            </div>
            <div>
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">设备类型 *</label>
                <select id="type-${deviceCount}" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
                    <option value="cisco">Cisco</option>
                    <option value="huawei">华为</option>
                    <option value="h3c">H3C</option>
                    <option value="ruijie">锐捷</option>
                    <option value="juniper">Juniper</option>
                    <option value="fortinet">飞塔</option>
                </select>
            </div>
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px;">
            <div>
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">用户名 *</label>
                <input type="text" id="username-${deviceCount}" value="admin" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
            </div>
            <div>
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">密码 *</label>
                <input type="password" id="password-${deviceCount}" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
            </div>
        </div>
        <div>
            <label style="display: block; margin-bottom: 5px; font-weight: bold;">描述</label>
            <input type="text" id="desc-${deviceCount}" placeholder="核心交换机/边界路由器等" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
        </div>
    `;

    devicesListDiv.appendChild(formDiv);
    addMoreDeviceBtn.style.display = 'block';
}

/**
 * 删除设备表单
 */
function removeDevice(id) {
    const deviceForm = document.getElementById(`device-${id}`);
    if (deviceForm) {
        deviceForm.remove();
    }
}

/**
 * 收集手动添加的设备
 */
function collectManualDevices() {
    const manualDevices = [];
    const deviceForms = devicesListDiv.querySelectorAll('.device-form');

    for (let form of deviceForms) {
        // 跳过已加载的设备（绿色背景的）
        if (form.style.background === 'rgb(232, 245, 233)') {
            continue;
        }

        const id = form.id.split('-')[1];
        const ip = document.getElementById(`ip-${id}`)?.value.trim();
        const type = document.getElementById(`type-${id}`)?.value;
        const username = document.getElementById(`username-${id}`)?.value.trim();
        const password = document.getElementById(`password-${id}`)?.value;
        const desc = document.getElementById(`desc-${id}`)?.value.trim();

        if (!ip || !username || !password) {
            throw new Error(`设备 #${id} 的IP、用户名和密码为必填项`);
        }

        manualDevices.push({ ip, type, username, password, description: desc || `设备${id}` });
    }

    return manualDevices;
}

/**
 * 开始诊断
 */
async function startDiagnosis() {
    // 验证输入
    if (selectedProtocols.length === 0) {
        alert('请至少选择一个路由协议');
        return;
    }

    // 收集所有设备（已加载的 + 手动添加的）
    try {
        const manualDevices = collectManualDevices();
        const allDevices = [...devicesList, ...manualDevices];

        if (allDevices.length === 0) {
            alert('请至少配置一个设备');
            return;
        }

        // 开始诊断
        showLoading('正在连接设备并执行诊断命令...');
        updateStatus('诊断中', 'running');
        progressInfo.innerHTML = '<p>正在连接设备...</p>';

        const response = await fetch('/api/routing/diagnose', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                devices: allDevices,
                protocols: selectedProtocols,
                save_report: true
            })
        });

        const data = await response.json();
        hideLoading();

        if (data.success) {
            diagnosisReport = data.report;
            displayDiagnosisResults(data.report);
            updateStatus('诊断完成', 'success');
        } else {
            alert('诊断失败: ' + (data.error || '未知错误'));
            updateStatus('诊断失败', 'error');
        }

    } catch (error) {
        hideLoading();
        alert(error.message || '发生错误');
        updateStatus('错误', 'error');
    }
}

/**
 * 显示诊断结果
 */
function displayDiagnosisResults(report) {
    // 显示进度信息
    progressInfo.innerHTML = `
        <p>✅ 已诊断 ${report.diagnosis_results.length} 台设备</p>
        <p>✅ AI分析已完成</p>
    `;

    // 显示AI分析报告
    analysisReport.innerHTML = `
        <div style="white-space: pre-wrap; font-family: 'Courier New', monospace; background: #f8f9fa; padding: 15px; border-radius: 5px; max-height: 400px; overflow-y: auto;">
${report.analysis_report}
        </div>
    `;

    // 构建完整报告
    let fullReportText = '=' .repeat(60) + '\n';
    fullReportText += '路由协议诊断报告\n';
    fullReportText += '=' .repeat(60) + '\n\n';

    fullReportText += '## 诊断设备\n\n';
    report.diagnosis_results.forEach((result, index) => {
        fullReportText += `${index + 1}. ${result.device}\n`;
        fullReportText += `   状态: ${result.success ? '✅ 成功' : '❌ 失败'}\n`;
        if (!result.success) {
            fullReportText += `   错误: ${result.error}\n`;
        }
        fullReportText += '\n';
    });

    fullReportText += '\n' + '=' .repeat(60) + '\n';
    fullReportText += '## AI分析报告\n';
    fullReportText += '=' .repeat(60) + '\n\n';
    fullReportText += report.analysis_report;

    fullReport.textContent = fullReportText;
    fullReportSection.style.display = 'block';
}

/**
 * 下载报告
 */
function downloadReport() {
    if (!diagnosisReport) {
        alert('没有可下载的报告');
        return;
    }

    const reportText = fullReport.textContent;
    const blob = new Blob([reportText], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `routing_diagnosis_${new Date().getTime()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}

/**
 * 清空配置
 */
function clearConfig() {
    if (confirm('确定要清空所有配置吗？')) {
        // 清空协议选择
        selectedProtocols = [];
        protocolGrid.querySelectorAll('input[type="checkbox"]').forEach(cb => {
            cb.checked = false;
            cb.closest('.protocol-option').classList.remove('selected');
        });

        // 清空设备列表
        devicesList = [];
        deviceCount = 0;
        devicesListDiv.innerHTML = '';
        addMoreDeviceBtn.style.display = 'none';

        // 清空报告
        diagnosisReport = null;
        progressInfo.innerHTML = '<p class="empty-tip">等待开始...</p>';
        analysisReport.innerHTML = '<p class="empty-tip">等待诊断结果...</p>';
        fullReportSection.style.display = 'none';
        fullReport.textContent = '';

        updateStatus('等待配置', 'waiting');
    }
}

// 页面加载完成
document.addEventListener('DOMContentLoaded', () => {
    console.log('路由协议诊断页面已加载');
    loadProtocols();
});