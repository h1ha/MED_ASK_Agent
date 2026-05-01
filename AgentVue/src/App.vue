<template>
  <div class="min-h-screen bg-gray-50 flex flex-col">
    <!-- 顶部栏 -->
    <header class="bg-blue-600 text-white p-4 shadow-md text-xl font-bold flex items-center">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
      慢病管理 AI 助理
    </header>

    <main class="flex-1 flex overflow-hidden p-6 gap-6 max-w-7xl mx-auto w-full">
      <!-- 左侧：对话窗口 -->
      <div class="flex-1 bg-white rounded-xl shadow-lg flex flex-col overflow-hidden">
        <div class="flex-1 p-6 overflow-y-auto space-y-4" ref="chatBox">
          <div v-for="(msg, index) in messages" :key="index" :class="msg.role === 'user' ? 'text-right' : 'text-left'">
            <div :class="[
              'inline-block p-4 rounded-2xl max-w-[80%] shadow-sm',
              msg.role === 'user' 
                ? 'bg-blue-500 text-white rounded-br-sm' 
                : 'bg-gray-100 text-gray-800 rounded-bl-sm whitespace-pre-wrap'
            ]">
              {{ msg.content }}
            </div>
          </div>
          <div v-if="loading" class="text-left">
            <div class="inline-block p-4 rounded-2xl bg-gray-100 text-gray-500 rounded-bl-sm">
              思考中...
            </div>
          </div>
        </div>
        
        <div class="p-4 border-t bg-gray-50 flex gap-3">
          <input 
            v-model="inputQuery" 
            @keyup.enter="sendMessage" 
            type="text" 
            class="flex-1 border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-shadow" 
            placeholder="请输入您的健康问题..." 
            :disabled="loading" 
          />
          <button 
            @click="sendMessage" 
            class="bg-blue-600 text-white px-8 py-3 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 font-medium transition-colors" 
            :disabled="loading || !inputQuery.trim()"
          >
            发送
          </button>
        </div>
      </div>

      <!-- 右侧：实时体征面板 -->
      <div class="w-80 bg-white rounded-xl shadow-lg p-6 flex flex-col">
        <h2 class="text-lg font-bold mb-6 flex items-center gap-2 border-b pb-3">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-gray-500" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clip-rule="evenodd" /></svg>
          实时体征面板
        </h2>
        
        <div v-if="vitals" class="space-y-4">
          <div class="p-4 rounded-lg bg-blue-50 border border-blue-100">
            <div class="text-sm text-gray-500 mb-1">当前血压</div>
            <div class="text-2xl font-bold text-gray-800">{{ vitals.blood_pressure }}</div>
          </div>
          <div class="p-4 rounded-lg bg-blue-50 border border-blue-100">
            <div class="text-sm text-gray-500 mb-1">当前空腹血糖</div>
            <div class="text-2xl font-bold text-gray-800">{{ vitals.blood_sugar }}</div>
          </div>
          
          <div v-if="vitals.status === 'hypertension'" class="mt-6 p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg shadow-sm animate-pulse">
            <div class="font-bold flex items-center gap-2 mb-1">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" /></svg>
              血压红色预警
            </div>
            <div class="text-sm mt-1 leading-relaxed">检测到您的血压异常升高，请立即注意休息，必要时查收相关指南或就医！</div>
          </div>
          <div v-else class="mt-6 p-4 bg-green-50 border border-green-200 text-green-700 rounded-lg shadow-sm">
            <div class="font-bold flex items-center gap-2">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" /></svg>
              体征状态正常
            </div>
            <div class="text-sm mt-1">继续保持健康的生活作息！</div>
          </div>
        </div>
        <div v-else class="text-center py-10 text-gray-400">
          <svg class="animate-spin h-8 w-8 mx-auto mb-4" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
          <p>正在加载体征数据...</p>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue';

const userId = 'user_123';
const baseUrl = 'http://localhost:8000';

const inputQuery = ref('');
const messages = ref([
  { role: 'ai', content: '您好！我是您的慢病管理 AI 助理。我已连接您的实时体征设备。请问今天感觉怎么样？有什么我可以帮您的吗？' }
]);
const loading = ref(false);
const chatBox = ref(null);

const vitals = ref(null);

const scrollToBottom = async () => {
  await nextTick();
  if (chatBox.value) {
    chatBox.value.scrollTop = chatBox.value.scrollHeight;
  }
};

const fetchVitals = async () => {
  try {
    const res = await fetch(baseUrl + '/vitals/' + userId);
    if(res.ok) {
      const data = await res.json();
      vitals.value = data;
    }
  } catch (e) {
    console.error('获取生命体征失败:', e);
  }
};

const sendMessage = async () => {
  if (!inputQuery.value.trim() || loading.value) return;

  const userMessage = inputQuery.value.trim();
  messages.value.push({ role: 'user', content: userMessage });
  inputQuery.value = '';
  loading.value = true;
  await scrollToBottom();

  try {
    const res = await fetch(baseUrl + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: userMessage, user_id: userId })
    });
    
    if(!res.ok) throw new Error("HTTP " + res.status);
    
    const data = await res.json();
    messages.value.push({ 
      role: 'ai', 
      content: data.answer || "请求成功，但未能获取有效回答。请检查 Dify API 的返回字段结构。" 
    });
  } catch (e) {
    console.error('聊天请求失败:', e);
    messages.value.push({ role: 'ai', content: "网络错误，请稍后再试或检查 FastAPI 是否已启动。" });
  } finally {
    loading.value = false;
    await scrollToBottom();
  }
};

onMounted(() => {
  fetchVitals();
  setInterval(() => {
    fetchVitals();
  }, 10000);
});
</script>

<style>
/* 自定义滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 10px;
}
</style>

