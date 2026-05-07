# ===================== 【封装好的AI工具类 - 黑盒子】 =====================
# 你完全不用看懂这里面的代码！！！ 直接用就行
import dashscope
from dashscope import Generation
from http import HTTPStatus
import os
import streamlit as st

class AliChatAI:
    def __init__(self, api_key="", system_prompt="你是一个友好的AI助手"):
        # 自动配置密钥
        self._set_api_key(api_key)
        # 初始化对话历史 + 全局人设
        self.messages = [{"role": "system", "content": system_prompt}]

    def _set_api_key(self, api_key):
        # 自动配置密钥（环境变量 + 手动传入）
        if api_key:
            dashscope.api_key = api_key
        elif os.getenv('DASHSCOPE_API_KEY'):
            dashscope.api_key = os.getenv('DASHSCOPE_API_KEY')

    def send_message(self, user_input):
        # """
        # 唯一对外接口！！！
        # 输入：用户说的话
        # 输出：AI回复的话（失败返回错误提示）
        # """
        if not user_input.strip():
            return "请输入有效内容~"

        # 1. 添加用户消息
        self.messages.append({"role": "user", "content": user_input})

        try:
            # 2. 调用阿里云AI（封装所有逻辑）
            response = Generation.call(
                model='qwen-turbo',
                messages=self.messages,
                result_format='message'
            )

            # 3. HTTP状态判断 + 提取回复
            if response.status_code == HTTPStatus.OK:
                reply = response.output.choices[0]['message']['content']
                # 4. 添加AI回复到历史
                self.messages.append({"role": "assistant", "content": reply})
                return reply
            else:
                # 出错：清理上下文
                self.messages.pop()
                return f"❌ AI出错了：{response.message}"

        except Exception as e:
            self.messages.pop()
            return f"❌ 网络错误：{str(e)}"
# ===================== 【Streamlit 极简界面】 =====================

# 1. 初始化AI（只改这里！设置你的密钥 + 人设）
# 第一次运行，把你的阿里云API_KEY填进去
if "ai" not in st.session_state:
    st.session_state.ai = AliChatAI(
        api_key="DASHSCOPE_API_KEY",  # 你的密钥
        system_prompt="你是砂狼白子，活泼可爱，叫我主人"  # 全局人设
    )

# 2. 网页标题
st.title("🎀 白子专属聊天框")
st.header("阿拜多斯高等学院 - 砂狼白子")

# 3. 显示历史对话
for msg in st.session_state.ai.messages:
    role = msg["role"]
    content = msg["content"]
    if role == "user":
        with st.chat_message("user"):
            st.write(content)
    elif role == "assistant":
        with st.chat_message("assistant"):
            st.write(content)

# 4. 用户输入
user_text = st.chat_input("和白子聊天吧~")


# 👇 从这里开始，替换你原来的 if user_text 代码
if user_text:
    # 1. 优先拦截退出指令（你的核心设计！）
    if user_text.lower() in ['quit', 'exit', '退出']:
        st.success("🤖 白子：再见啦老师，我会一直在这里等你回来的~")
        st.stop()  # 直接终止，绝不发给AI！

    # 2. 过滤空消息
    if not user_text.strip():
        st.warning("请输入有效内容哦~")
        st.stop()
        # 3. 正常消息才发给AI
    ai_reply = st.session_state.ai.send_message(user_text)
    st.rerun()