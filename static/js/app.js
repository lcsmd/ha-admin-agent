const socket = io();
let sessionId = null;
let ttsEnabled = false;
let recognition = null;
let isRecording = false;

socket.on('connect', () => {
    console.log('Connected to server');
    updateStatus('Connected', 'text-green-400');
    loadDashboardData();
});

socket.on('connected', (data) => {
    sessionId = data.session_id;
    console.log('Session ID:', sessionId);
});

socket.on('disconnect', () => {
    console.log('Disconnected from server');
    updateStatus('Disconnected', 'text-red-400');
});

socket.on('response', (data) => {
    hideTypingIndicator();
    addMessage(data.message, 'assistant');
    
    // Speak response if TTS is enabled
    if (ttsEnabled) {
        speakText(data.message);
    }
    
    enableInput();
});

socket.on('thinking', (data) => {
    showTypingIndicator();
});

socket.on('error', (data) => {
    hideTypingIndicator();
    addMessage(`Error: ${data.message}`, 'error');
    enableInput();
});

socket.on('reset_complete', (data) => {
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.innerHTML = '';
    addMessage('Conversation history has been cleared. How can I help you?', 'assistant');
});

function updateStatus(text, className) {
    const status = document.getElementById('status');
    status.textContent = text;
    status.className = `text-sm ${className}`;
}

function addMessage(text, role) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message flex gap-3';
    
    if (role === 'user') {
        messageDiv.classList.add('flex-row-reverse');
        messageDiv.innerHTML = `
            <div class="w-8 h-8 md:w-10 md:h-10 rounded-full bg-gradient-to-br from-green-400 to-blue-500 flex items-center justify-center flex-shrink-0">
                <i class="fas fa-user text-sm md:text-base"></i>
            </div>
            <div class="flex-1 flex justify-end">
                <div class="bg-gradient-to-r from-green-500 to-blue-500 rounded-2xl rounded-tr-none p-3 md:p-4 max-w-2xl">
                    <p class="whitespace-pre-wrap text-sm md:text-base">${escapeHtml(text)}</p>
                </div>
            </div>
        `;
    } else if (role === 'assistant') {
        messageDiv.innerHTML = `
            <div class="w-8 h-8 md:w-10 md:h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center flex-shrink-0">
                <i class="fas fa-robot text-sm md:text-base"></i>
            </div>
            <div class="flex-1">
                <div class="bg-white/20 rounded-2xl rounded-tl-none p-3 md:p-4 max-w-2xl">
                    <p class="whitespace-pre-wrap text-sm md:text-base">${formatMessage(text)}</p>
                </div>
            </div>
        `;
    } else if (role === 'error') {
        messageDiv.innerHTML = `
            <div class="w-8 h-8 md:w-10 md:h-10 rounded-full bg-red-500 flex items-center justify-center flex-shrink-0">
                <i class="fas fa-exclamation-triangle text-sm md:text-base"></i>
            </div>
            <div class="flex-1">
                <div class="bg-red-500/30 border border-red-500 rounded-2xl rounded-tl-none p-3 md:p-4 max-w-2xl">
                    <p class="whitespace-pre-wrap text-sm md:text-base">${escapeHtml(text)}</p>
                </div>
            </div>
        `;
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    const indicator = document.createElement('div');
    indicator.id = 'typingIndicator';
    indicator.className = 'message flex gap-3';
    indicator.innerHTML = `
        <div class="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center flex-shrink-0">
            <i class="fas fa-robot"></i>
        </div>
        <div class="flex-1">
            <div class="bg-white/20 rounded-2xl rounded-tl-none p-4 inline-block">
                <div class="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        </div>
    `;
    chatMessages.appendChild(indicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    addMessage(message, 'user');
    socket.emit('message', { message: message });
    
    input.value = '';
    disableInput();
}

function disableInput() {
    const input = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    input.disabled = true;
    sendBtn.disabled = true;
    sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Thinking...';
}

function enableInput() {
    const input = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    input.disabled = false;
    sendBtn.disabled = false;
    sendBtn.innerHTML = '<i class="fas fa-paper-plane"></i> Send';
    input.focus();
}

function resetConversation() {
    if (confirm('Are you sure you want to reset the conversation?')) {
        socket.emit('reset');
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatMessage(text) {
    text = escapeHtml(text);
    
    // Format code blocks
    text = text.replace(/```(\w+)?\n([\s\S]*?)```/g, (match, lang, code) => {
        return `<pre class="bg-black/30 p-3 rounded-lg mt-2 mb-2 overflow-x-auto"><code class="text-sm text-green-300">${code.trim()}</code></pre>`;
    });
    
    // Format inline code
    text = text.replace(/`([^`]+)`/g, '<code class="bg-black/30 px-2 py-1 rounded text-green-300">$1</code>');
    
    // Format bold
    text = text.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    
    // Format links
    text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" class="text-blue-300 underline" target="_blank">$1</a>');
    
    return text;
}

async function loadDashboardData() {
    try {
        const [health, entities, areas, automations] = await Promise.all([
            fetch('/api/health').then(r => r.json()),
            fetch('/api/entities').then(r => r.json()),
            fetch('/api/areas').then(r => r.json()),
            fetch('/api/automations').then(r => r.json())
        ]);
        
        if (health.status === 'ok') {
            updateStatus(`Connected to HA v${health.ha_version}`, 'text-green-400');
            document.getElementById('haVersion').textContent = health.ha_version;
            document.getElementById('haLocation').textContent = health.ha_location;
            document.getElementById('llmModel').textContent = health.llm_model;
            
            const sshStatus = document.getElementById('sshStatus');
            if (health.ssh_enabled) {
                sshStatus.textContent = 'Enabled';
                sshStatus.className = 'text-xs px-2 py-1 rounded-full bg-green-500/30 text-green-300';
            } else {
                sshStatus.textContent = 'Disabled';
                sshStatus.className = 'text-xs px-2 py-1 rounded-full bg-gray-500/30 text-gray-300';
            }
        }
        
        document.getElementById('entityCount').textContent = Array.isArray(entities) ? entities.length : 0;
        document.getElementById('areaCount').textContent = Array.isArray(areas) ? areas.length : 0;
        document.getElementById('automationCount').textContent = Array.isArray(automations) ? automations.length : 0;
        
    } catch (error) {
        console.error('Failed to load dashboard data:', error);
        updateStatus('Connection error', 'text-red-400');
    }
}

// Event Listeners
document.getElementById('sendBtn').addEventListener('click', sendMessage);

document.getElementById('messageInput').addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

document.getElementById('resetBtn').addEventListener('click', resetConversation);

document.getElementById('refreshBtn').addEventListener('click', loadDashboardData);

// Example command buttons
document.querySelectorAll('.example-cmd').forEach(button => {
    button.addEventListener('click', () => {
        const command = button.textContent.trim().replace(/^"|"$/g, '');
        document.getElementById('messageInput').value = command;
        document.getElementById('messageInput').focus();
    });
});

// Voice Functions
function initSpeechRecognition() {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US';
        
        recognition.onstart = () => {
            isRecording = true;
            const voiceBtn = document.getElementById('voiceBtn');
            const voiceStatus = document.getElementById('voiceStatus');
            voiceBtn.classList.add('active', 'recording');
            voiceBtn.innerHTML = '<i class="fas fa-stop"></i>';
            voiceStatus.textContent = 'Listening... Speak now';
            voiceStatus.classList.remove('hidden');
        };
        
        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            document.getElementById('messageInput').value = transcript;
            document.getElementById('voiceStatus').textContent = `Heard: "${transcript}"`;
            setTimeout(() => {
                sendMessage();
            }, 500);
        };
        
        recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            const voiceStatus = document.getElementById('voiceStatus');
            voiceStatus.textContent = `Error: ${event.error}`;
            voiceStatus.classList.remove('hidden');
            setTimeout(() => {
                voiceStatus.classList.add('hidden');
            }, 3000);
            resetVoiceButton();
        };
        
        recognition.onend = () => {
            resetVoiceButton();
        };
    } else {
        console.warn('Speech recognition not supported in this browser');
    }
}

function resetVoiceButton() {
    isRecording = false;
    const voiceBtn = document.getElementById('voiceBtn');
    voiceBtn.classList.remove('active', 'recording');
    voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
    setTimeout(() => {
        document.getElementById('voiceStatus').classList.add('hidden');
    }, 2000);
}

function toggleVoiceInput() {
    if (!recognition) {
        alert('Speech recognition is not supported in your browser. Please use Chrome, Edge, or Safari.');
        return;
    }
    
    if (isRecording) {
        recognition.stop();
    } else {
        recognition.start();
    }
}

function speakText(text) {
    // Cancel any ongoing speech
    window.speechSynthesis.cancel();
    
    // Remove markdown formatting for better speech
    let cleanText = text
        .replace(/\*\*([^*]+)\*\*/g, '$1')  // Remove bold
        .replace(/`([^`]+)`/g, '$1')         // Remove code blocks
        .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')  // Remove links, keep text
        .replace(/#{1,6}\s/g, '')            // Remove headers
        .replace(/\n+/g, '. ');              // Replace newlines with pauses
    
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    
    // Try to use a good quality voice
    const voices = window.speechSynthesis.getVoices();
    const preferredVoice = voices.find(voice => 
        voice.lang.startsWith('en') && (voice.name.includes('Google') || voice.name.includes('Microsoft'))
    );
    if (preferredVoice) {
        utterance.voice = preferredVoice;
    }
    
    window.speechSynthesis.speak(utterance);
}

function toggleTTS() {
    ttsEnabled = !ttsEnabled;
    const ttsStatus = document.getElementById('ttsStatus');
    const ttsToggle = document.getElementById('ttsToggle');
    
    if (ttsEnabled) {
        ttsStatus.textContent = 'TTS On';
        ttsToggle.classList.add('bg-green-500/30');
        ttsToggle.classList.remove('bg-white/10');
        
        // Test TTS
        const utterance = new SpeechSynthesisUtterance('Text to speech enabled');
        utterance.rate = 1.2;
        utterance.volume = 0.8;
        window.speechSynthesis.speak(utterance);
    } else {
        ttsStatus.textContent = 'TTS Off';
        ttsToggle.classList.remove('bg-green-500/30');
        ttsToggle.classList.add('bg-white/10');
        window.speechSynthesis.cancel();
    }
}

// Voice button event listener
document.getElementById('voiceBtn').addEventListener('click', toggleVoiceInput);

// TTS toggle event listener
document.getElementById('ttsToggle').addEventListener('click', toggleTTS);

// Initialize speech recognition on page load
initSpeechRecognition();

// Load voices for TTS
if ('speechSynthesis' in window) {
    window.speechSynthesis.onvoiceschanged = () => {
        window.speechSynthesis.getVoices();
    };
}

// Initial load
loadDashboardData();
