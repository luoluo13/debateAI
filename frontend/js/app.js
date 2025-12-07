// ==================== 全局状态 ====================
const state = {
    currentDebateId: null,
    pollingInterval: null,
    apiKeys: {},
    currentHistoryId: null,
    lastMessageCount: 0  // 跟踪已显示的消息数量
};

// ==================== 工具函数 ====================
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function showPage(pageId) {
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    document.getElementById(pageId).classList.add('active');
}

function formatDateTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// ==================== localStorage管理 ====================
function loadApiKeys() {
    const saved = localStorage.getItem('ai_debate_api_keys');
    if (saved) {
        state.apiKeys = JSON.parse(saved);
        // 填充设置表单
        document.getElementById('qwenKey').value = state.apiKeys.qwen || '';
        document.getElementById('doubaoKey').value = state.apiKeys.doubao || '';
        document.getElementById('deepseekKey').value = state.apiKeys.deepseek || '';
        document.getElementById('claudeKey').value = state.apiKeys.claude || '';
        document.getElementById('ollamaUrl').value = state.apiKeys.ollama_url || 'http://localhost:11434';
    }
}

function saveApiKeys() {
    state.apiKeys = {
        qwen: document.getElementById('qwenKey').value.trim(),
        doubao: document.getElementById('doubaoKey').value.trim(),
        deepseek: document.getElementById('deepseekKey').value.trim(),
        claude: document.getElementById('claudeKey').value.trim(),
        ollama_url: document.getElementById('ollamaUrl').value.trim() || 'http://localhost:11434'
    };
    localStorage.setItem('ai_debate_api_keys', JSON.stringify(state.apiKeys));
    showToast('设置已保存', 'success');
}

function loadHistory() {
    const saved = localStorage.getItem('ai_debate_history');
    return saved ? JSON.parse(saved) : [];
}

function saveHistory(debateData) {
    const history = loadHistory();
    history.unshift(debateData);
    // 最多保存50条历史
    if (history.length > 50) {
        history.pop();
    }
    localStorage.setItem('ai_debate_history', JSON.stringify(history));
}

function deleteHistoryItem(id) {
    const history = loadHistory();
    const filtered = history.filter(item => item.id !== id);
    localStorage.setItem('ai_debate_history', JSON.stringify(filtered));
}

function clearAllHistory() {
    localStorage.removeItem('ai_debate_history');
}

// 提示词管理
const defaultPrompts = {
    pro: "你是一位专业的辩手，现在代表正方参与辩论。请基于给定的辩题，提出有力的论据和论证，支持正方观点。你的发言应该：1) 逻辑清晰、论据充分；2) 引用事实和数据支持观点；3) 针对反方论点进行有效反驳；4) 语言简洁有力，避免冗长。",
    con: "你是一位专业的辩手，现在代表反方参与辩论。请基于给定的辩题，提出有力的论据和论证，支持反方观点。你的发言应该：1) 逻辑清晰、论据充分；2) 引用事实和数据支持观点；3) 针对正方论点进行有效反驳；4) 语言简洁有力，避免冗长。"
};

function savePrompts() {
    const prompts = {
        pro: document.getElementById('proPrompt').value || defaultPrompts.pro,
        con: document.getElementById('conPrompt').value || defaultPrompts.con
    };
    localStorage.setItem('ai_debate_prompts', JSON.stringify(prompts));
    showToast('提示词已保存', 'success');
}

function loadPrompts() {
    const saved = localStorage.getItem('ai_debate_prompts');
    if (saved) {
        const prompts = JSON.parse(saved);
        document.getElementById('proPrompt').value = prompts.pro || defaultPrompts.pro;
        document.getElementById('conPrompt').value = prompts.con || defaultPrompts.con;
    } else {
        document.getElementById('proPrompt').value = defaultPrompts.pro;
        document.getElementById('conPrompt').value = defaultPrompts.con;
    }
}

function resetPrompt(side) {
    if (side === 'pro') {
        document.getElementById('proPrompt').value = defaultPrompts.pro;
    } else {
        document.getElementById('conPrompt').value = defaultPrompts.con;
    }
    showToast(`${side === 'pro' ? '正方' : '反方'}提示词已恢复默认`, 'success');
}

// 保存配置
function saveDebateConfig() {
    // 获取正方模型版本
    let proModel = '';
    const proProvider = document.getElementById('proProvider').value;
    if (proProvider === 'ollama') {
        proModel = document.getElementById('proModelSelect').value;
    } else {
        proModel = document.getElementById('proModel').value;
    }
    
    // 获取反方模型版本
    let conModel = '';
    const conProvider = document.getElementById('conProvider').value;
    if (conProvider === 'ollama') {
        conModel = document.getElementById('conModelSelect').value;
    } else {
        conModel = document.getElementById('conModel').value;
    }
    
    const config = {
        topic: document.getElementById('topic').value,
        proProvider: proProvider,
        proModel: proModel,
        proStance: document.getElementById('proStance').value,
        conProvider: conProvider,
        conModel: conModel,
        conStance: document.getElementById('conStance').value,
        firstSpeaker: document.getElementById('firstSpeaker').value,
        maxRounds: document.getElementById('maxRounds').value
    };
    localStorage.setItem('ai_debate_config', JSON.stringify(config));
}

// 恢复配置
async function loadDebateConfig() {
    const saved = localStorage.getItem('ai_debate_config');
    if (saved) {
        const config = JSON.parse(saved);
        if (config.topic) document.getElementById('topic').value = config.topic;
        
        // 恢复正方配置
        if (config.proProvider) {
            document.getElementById('proProvider').value = config.proProvider;
            const modelGroup = document.getElementById('proModelGroup');
            const modelInput = document.getElementById('proModel');
            const modelSelect = document.getElementById('proModelSelect');
            
            if (config.proProvider) {
                modelGroup.style.display = 'block';
                
                if (config.proProvider === 'ollama') {
                    modelInput.style.display = 'none';
                    modelSelect.style.display = 'block';
                    await loadOllamaModels(modelSelect);
                    if (config.proModel) modelSelect.value = config.proModel;
                } else {
                    modelInput.style.display = 'block';
                    modelSelect.style.display = 'none';
                    if (config.proModel) modelInput.value = config.proModel;
                }
            }
        }
        if (config.proStance) document.getElementById('proStance').value = config.proStance;
        
        // 恢复反方配置
        if (config.conProvider) {
            document.getElementById('conProvider').value = config.conProvider;
            const modelGroup = document.getElementById('conModelGroup');
            const modelInput = document.getElementById('conModel');
            const modelSelect = document.getElementById('conModelSelect');
            
            if (config.conProvider) {
                modelGroup.style.display = 'block';
                
                if (config.conProvider === 'ollama') {
                    modelInput.style.display = 'none';
                    modelSelect.style.display = 'block';
                    await loadOllamaModels(modelSelect);
                    if (config.conModel) modelSelect.value = config.conModel;
                } else {
                    modelInput.style.display = 'block';
                    modelSelect.style.display = 'none';
                    if (config.conModel) modelInput.value = config.conModel;
                }
            }
        }
        if (config.conStance) document.getElementById('conStance').value = config.conStance;
        
        if (config.firstSpeaker) document.getElementById('firstSpeaker').value = config.firstSpeaker;
        if (config.maxRounds) document.getElementById('maxRounds').value = config.maxRounds;
    }
}

// ==================== 模型配置 ====================
const defaultModels = {
    qwen: 'qwen-max',
    doubao: 'doubao-pro-4k',
    deepseek: 'deepseek-chat',
    claude: 'claude-3-5-sonnet-20241022',
    ollama: 'qwen:7b'
};

function setupProviderListener(side) {
    const providerSelect = document.getElementById(`${side}Provider`);
    const modelGroup = document.getElementById(`${side}ModelGroup`);
    const modelInput = document.getElementById(`${side}Model`);
    const modelSelect = document.getElementById(`${side}ModelSelect`);
    
    providerSelect.addEventListener('change', async () => {
        const provider = providerSelect.value;
        
        if (!provider) {
            modelGroup.style.display = 'none';
            return;
        }
        
        modelGroup.style.display = 'block';
        
        if (provider === 'ollama') {
            // Ollama显示下拉列表
            modelInput.style.display = 'none';
            modelSelect.style.display = 'block';
            await loadOllamaModels(modelSelect);
        } else {
            // 其他显示输入框
            modelInput.style.display = 'block';
            modelSelect.style.display = 'none';
            modelInput.value = defaultModels[provider] || '';
        }
    });
}

async function loadOllamaModels(selectElement) {
    try {
        selectElement.innerHTML = '<option value="">加载中...</option>';
        
        const ollamaUrl = state.apiKeys.ollama_url || 'http://localhost:11434';
        const response = await fetch('/api/health/ollama', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ollama_url: ollamaUrl })
        });
        
        const data = await response.json();
        
        if (data.status === 'ok' && data.available_models.length > 0) {
            selectElement.innerHTML = data.available_models
                .map(model => `<option value="${model}">${model}</option>`)
                .join('');
        } else {
            selectElement.innerHTML = '<option value="">无可用模型</option>';
            showToast('未找到Ollama模型，请先拉取模型', 'error');
        }
    } catch (error) {
        selectElement.innerHTML = '<option value="">加载失败</option>';
        showToast('加载Ollama模型失败', 'error');
    }
}

// ==================== 辩论功能 ====================
async function startDebate() {
    // 验证输入
    const topic = document.getElementById('topic').value.trim();
    if (!topic) {
        showToast('请输入辩论主题', 'error');
        return;
    }
    
    const proProvider = document.getElementById('proProvider').value;
    const conProvider = document.getElementById('conProvider').value;
    
    if (!proProvider || !conProvider) {
        showToast('请选择正反方AI模型', 'error');
        return;
    }
    
    // 获取模型名称
    let proModel, conModel;
    
    if (proProvider === 'ollama') {
        proModel = document.getElementById('proModelSelect').value;
    } else {
        proModel = document.getElementById('proModel').value.trim() || defaultModels[proProvider];
    }
    
    if (conProvider === 'ollama') {
        conModel = document.getElementById('conModelSelect').value;
    } else {
        conModel = document.getElementById('conModel').value.trim() || defaultModels[conProvider];
    }
    
    if (!proModel || !conModel) {
        showToast('请选择或输入模型版本', 'error');
        return;
    }
    
    // 检查API密钥
    if (proProvider !== 'ollama' && !state.apiKeys[proProvider]) {
        showToast(`正方${proProvider}的API密钥未配置，请先在设置中配置`, 'error');
        return;
    }
    
    if (conProvider !== 'ollama' && !state.apiKeys[conProvider]) {
        showToast(`反方${conProvider}的API密钥未配置，请先在设置中配置`, 'error');
        return;
    }
    
    // 获取自定义提示词
    const savedPrompts = localStorage.getItem('ai_debate_prompts');
    const prompts = savedPrompts ? JSON.parse(savedPrompts) : defaultPrompts;
    
    // 构建请求
    const maxRounds = parseInt(document.getElementById('maxRounds').value);
    
    const requestData = {
        topic: topic,
        pro_side: {
            provider: proProvider,
            model: proModel,
            api_key: proProvider === 'ollama' ? null : state.apiKeys[proProvider],
            stance: document.getElementById('proStance').value.trim() || null,
            ollama_url: proProvider === 'ollama' ? state.apiKeys.ollama_url : null,
            system_prompt: prompts.pro
        },
        con_side: {
            provider: conProvider,
            model: conModel,
            api_key: conProvider === 'ollama' ? null : state.apiKeys[conProvider],
            stance: document.getElementById('conStance').value.trim() || null,
            ollama_url: conProvider === 'ollama' ? state.apiKeys.ollama_url : null,
            system_prompt: prompts.con
        },
        first_speaker: document.getElementById('firstSpeaker').value,
        max_rounds: maxRounds === 0 ? 999 : maxRounds  // 0表示无限，设为999轮
    };
    
    try {
        const response = await fetch('/api/debate/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '启动辩论失败');
        }
        
        const data = await response.json();
        state.currentDebateId = data.debate_id;
        
        // 显示辩论页面
        showDebatePage(requestData);
        
        // 开始轮询状态
        startPolling();
        
        showToast('辩论已开始', 'success');
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

function showDebatePage(config) {
    document.getElementById('debateTopic').textContent = config.topic;
    
    // 显示模型信息
    document.getElementById('proModelInfo').textContent = 
        `${config.pro_side.provider} / ${config.pro_side.model}`;
    document.getElementById('conModelInfo').textContent = 
        `${config.con_side.provider} / ${config.con_side.model}`;
    
    // 清空聊天消息容器
    document.getElementById('messagesContainer').innerHTML = '';
    
    // 重置消息计数
    state.lastMessageCount = 0;
    
    showPage('debatePage');
}

async function pollDebateStatus() {
    if (!state.currentDebateId) return;
    
    try {
        const response = await fetch(`/api/debate/${state.currentDebateId}/status`);
        const data = await response.json();
        
        // 更新进度
        document.getElementById('debateProgress').textContent = 
            `第 ${data.current_round}/${data.max_rounds} 轮`;
        
        // 更新消息
        updateMessages(data.messages);
        
        // 检查状态
        if (data.status === 'completed') {
            stopPolling();
            showToast('辩论已完成', 'success');
            document.getElementById('debateProgress').textContent = '辩论完成';
            
            // 保存到历史
            saveDebateToHistory(data);
        } else if (data.status === 'error') {
            stopPolling();
            showToast(`辩论出错: ${data.error}`, 'error');
            document.getElementById('debateProgress').textContent = '辩论出错';
        } else if (data.status === 'stopped') {
            stopPolling();
            document.getElementById('debateProgress').textContent = '辩论已停止';
        }
        
    } catch (error) {
        console.error('轮询错误:', error);
    }
}

function updateMessages(messages) {
    const container = document.getElementById('messagesContainer');
    
    // 只添加新消息，避免闪烁
    const currentMessageCount = messages.length;
    
    if (currentMessageCount > state.lastMessageCount) {
        // 只处理新增的消息
        const newMessages = messages.slice(state.lastMessageCount);
        
        newMessages.forEach(msg => {
            // 创建聊天消息元素
            const messageDiv = document.createElement('div');
            messageDiv.className = `chat-message ${msg.speaker}`;
            
            // 显示正方或反方
            const modelName = msg.speaker === 'pro' ? '正方' : '反方';
            
            messageDiv.innerHTML = `
                <div class="message-avatar">${modelName}</div>
                <div class="message-body">
                    <div class="message-meta">
                        <span class="message-round">第${msg.round}轮</span>
                        <span class="message-time">${formatDateTime(msg.timestamp)}</span>
                    </div>
                    <div class="message-bubble">${msg.content}</div>
                </div>
            `;
            
            container.appendChild(messageDiv);
        });
        
        // 滚动到底部
        container.scrollTop = container.scrollHeight;
        
        state.lastMessageCount = currentMessageCount;
    }
}

function saveDebateToHistory(debateData) {
    const topic = document.getElementById('debateTopic').textContent;
    const proInfo = document.getElementById('proModelInfo').textContent;
    const conInfo = document.getElementById('conModelInfo').textContent;
    
    const historyItem = {
        id: state.currentDebateId,
        topic: topic,
        timestamp: new Date().toISOString(),
        pro_side: {
            model_info: proInfo,
            stance: ''
        },
        con_side: {
            model_info: conInfo,
            stance: ''
        },
        max_rounds: debateData.max_rounds,
        messages: debateData.messages
    };
    
    saveHistory(historyItem);
}

function startPolling() {
    stopPolling();
    pollDebateStatus(); // 立即执行一次
    state.pollingInterval = setInterval(pollDebateStatus, 2000);
}

function stopPolling() {
    if (state.pollingInterval) {
        clearInterval(state.pollingInterval);
        state.pollingInterval = null;
    }
}

async function stopDebate() {
    if (!state.currentDebateId) return;
    
    try {
        const response = await fetch(`/api/debate/${state.currentDebateId}/stop`, {
            method: 'POST'
        });
        
        if (response.ok) {
            stopPolling();
            showToast('辩论已停止', 'success');
        }
    } catch (error) {
        showToast('停止辩论失败', 'error');
    }
}

// ==================== 历史记录 ====================
function renderHistory() {
    const history = loadHistory();
    const listDiv = document.getElementById('historyList');
    
    if (history.length === 0) {
        listDiv.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">📭</div>
                <p>暂无历史记录</p>
            </div>
        `;
        return;
    }
    
    listDiv.innerHTML = history.map(item => `
        <div class="history-item" onclick="showHistoryDetail('${item.id}')">
            <div class="history-item-header">
                <div class="history-topic">${item.topic}</div>
                <div class="history-time">${formatDateTime(item.timestamp)}</div>
            </div>
            <div class="history-meta">
                正方: ${item.pro_side.model_info} vs 反方: ${item.con_side.model_info} 
                | ${item.max_rounds}轮辩论
            </div>
        </div>
    `).join('');
}

function showHistoryDetail(id) {
    const history = loadHistory();
    const item = history.find(h => h.id === id);
    
    if (!item) {
        showToast('历史记录不存在', 'error');
        return;
    }
    
    state.currentHistoryId = id;
    
    // 生成聊天式消息列表
    const messagesHtml = item.messages.map(m => {
        const modelName = m.speaker === 'pro' ? '正方' : '反方';
        
        return `
            <div class="chat-message ${m.speaker}">
                <div class="message-avatar">${modelName}</div>
                <div class="message-body">
                    <div class="message-meta">
                        <span class="message-round">第${m.round}轮</span>
                        <span class="message-time">${formatDateTime(m.timestamp)}</span>
                    </div>
                    <div class="message-bubble">${m.content}</div>
                </div>
            </div>
        `;
    }).join('');
    
    const contentDiv = document.getElementById('historyDetailContent');
    contentDiv.innerHTML = `
        <h2 class="detail-topic">${item.topic}</h2>
        <div class="detail-meta">
            <div class="detail-meta-row">
                <span>时间：</span>
                <span>${formatDateTime(item.timestamp)}</span>
            </div>
            <div class="detail-meta-row">
                <span>正方：</span>
                <span>${item.pro_side.model_info}</span>
            </div>
            <div class="detail-meta-row">
                <span>反方：</span>
                <span>${item.con_side.model_info}</span>
            </div>
            <div class="detail-meta-row">
                <span>轮次：</span>
                <span>${item.max_rounds}轮</span>
            </div>
        </div>
        <div class="chat-container" style="height: 500px;">
            <div class="messages-list">
                ${messagesHtml}
            </div>
        </div>
    `;
    
    showPage('historyDetailPage');
}

function deleteCurrentHistory() {
    if (!state.currentHistoryId) return;
    
    if (confirm('确定要删除这条历史记录吗？')) {
        deleteHistoryItem(state.currentHistoryId);
        showToast('已删除', 'success');
        renderHistory();
        showPage('historyPage');
    }
}

function clearHistory() {
    if (confirm('确定要清空所有历史记录吗？此操作不可恢复！')) {
        clearAllHistory();
        showToast('历史记录已清空', 'success');
        renderHistory();
    }
}

// ==================== 导出功能 ====================
function showExportPage() {
    const history = loadHistory();
    const select = document.getElementById('exportDebateSelect');
    
    select.innerHTML = '<option value="">请选择辩论记录...</option>';
    
    history.forEach(item => {
        const option = document.createElement('option');
        option.value = item.id;
        option.textContent = `${item.topic} - ${formatDateTime(item.timestamp)}`;
        select.appendChild(option);
    });
    
    showPage('exportPage');
}

async function exportDebate(format) {
    const debateId = document.getElementById('exportDebateSelect').value;
    
    if (!debateId) {
        showToast('请先选择要导出的辩论记录', 'error');
        return;
    }
    
    const history = loadHistory();
    const debateData = history.find(item => item.id === debateId);
    
    if (!debateData) {
        showToast('找不到该辩论记录', 'error');
        return;
    }
    
    try {
        showToast('正在导出...', 'info');
        
        const response = await fetch(`/api/export/${format}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(debateData)
        });
        
        if (!response.ok) {
            throw new Error('导出失败');
        }
        
        // 下载文件
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `debate_${debateId}.${format}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        showToast('导出成功', 'success');
    } catch (error) {
        showToast(`导出失败: ${error.message}`, 'error');
    }
}

// ==================== Ollama测试 ====================
async function testOllama() {
    const ollamaUrl = document.getElementById('ollamaUrl').value.trim();
    
    if (!ollamaUrl) {
        showToast('请输入Ollama服务地址', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/health/ollama', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ollama_url: ollamaUrl })
        });
        
        const data = await response.json();
        
        if (data.status === 'ok') {
            showToast(`连接成功！找到 ${data.available_models.length} 个模型`, 'success');
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast('连接失败: ' + error.message, 'error');
    }
}

// ==================== 事件监听器 ====================
document.addEventListener('DOMContentLoaded', () => {
    // 加载API密钥
    loadApiKeys();
    
    // 加载辩论配置
    loadDebateConfig();
    
    // 设置模型监听器
    setupProviderListener('pro');
    setupProviderListener('con');
    
    // 监听配置变化，自动保存
    const configInputs = [
        'topic', 'proProvider', 'proModel', 'proModelSelect', 'proStance',
        'conProvider', 'conModel', 'conModelSelect', 'conStance', 'firstSpeaker', 'maxRounds'
    ];
    configInputs.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.addEventListener('change', saveDebateConfig);
            element.addEventListener('input', () => {
                // 延迟保存，避免频繁写入
                clearTimeout(element.saveTimeout);
                element.saveTimeout = setTimeout(saveDebateConfig, 500);
            });
        }
    });
    
    // 配置页面按钮
    document.getElementById('startDebateBtn').addEventListener('click', startDebate);
    
    // 辩论页面按钮
    document.getElementById('stopDebateBtn').addEventListener('click', stopDebate);
    document.getElementById('backToConfigBtn').addEventListener('click', () => {
        stopPolling();
        showPage('configPage');
    });
    
    // 设置按钮
    document.getElementById('settingsBtn').addEventListener('click', () => {
        loadApiKeys();
        showPage('settingsPage');
    });
    document.getElementById('saveSettingsBtn').addEventListener('click', saveApiKeys);
    document.getElementById('closeSettingsBtn').addEventListener('click', () => showPage('configPage'));
    document.getElementById('testOllamaBtn').addEventListener('click', testOllama);
    
    // 历史按钮
    document.getElementById('historyBtn').addEventListener('click', () => {
        renderHistory();
        showPage('historyPage');
    });
    document.getElementById('closeHistoryBtn').addEventListener('click', () => showPage('configPage'));
    document.getElementById('clearHistoryBtn').addEventListener('click', clearHistory);
    
    // 历史详情按钮
    document.getElementById('backToHistoryBtn').addEventListener('click', () => {
        renderHistory();
        showPage('historyPage');
    });
    document.getElementById('deleteHistoryBtn').addEventListener('click', deleteCurrentHistory);
    
    // 导出按钮
    document.getElementById('exportBtn').addEventListener('click', showExportPage);
    document.getElementById('closeExportBtn').addEventListener('click', () => showPage('configPage'));
    
    // 提示词按钮
    document.getElementById('promptBtn').addEventListener('click', () => {
        loadPrompts();
        showPage('promptPage');
    });
    document.getElementById('savePromptBtn').addEventListener('click', savePrompts);
    document.getElementById('closePromptBtn').addEventListener('click', () => showPage('configPage'));
});

// 页面卸载时停止轮询
window.addEventListener('beforeunload', () => {
    stopPolling();
});
