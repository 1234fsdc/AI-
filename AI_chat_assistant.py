
"""
    {st.session_state 就是给你的应用保存的工具，让页面刷新，数据不会丢失。}
    {st.chat_message：负责怎么显示聊天框（头像、角色、气泡）}
    {要做表单、填信息 → 用 text_input}
    {要做聊天、对话机器人 → 用 chat_input}
"""



import streamlit as st
import os
from openai import OpenAI

# 数字页面的配置项
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    # 布局
    layout="wide",
    # 侧边栏状态：
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.extremelycoolapp.com/help',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# This is a header. This is an *extremely* cool app!"
    }
)
# 标题
st.title("AI智能伴侣")

# logo
st.logo("c:\\Users\\木\\Desktop\\PythonStudy\\py_project01\\second\\resource\\logo.png")

# 初始化伴侣信息
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小沈"
if "nature" not in st.session_state:
    st.session_state.nature = "言简意赅的助手"

# 系统提示词
system_prompt = "你是助理，名字叫%s，性格是%s，语言简练"


# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []

# 展示聊天记录
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message['content'])
    # if message["role"] == "user":
    #     st.chat_message("user").write(message['content'])
    # elif message["role"] == "assistant":
    #     st.chat_message("assistant").write(message['content'])

# 左侧的侧边栏,with是上下文管理器
with st.sidebar:
    st.subheader("伴侣信息")
    # 姓名输入框
    nick_name = st.text_input("姓名", value=st.session_state.nick_name)
    st.session_state.nick_name = nick_name
    # 性格输入框
    nature = st.text_area("性格", value=st.session_state.nature)
    st.session_state.nature = nature

# 创建与AI大模型交互的客户端对象
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

# 消息输入框
prompt = st.chat_input("请输入您的消息")
if prompt: #字符串会自动转化为bool类型
    st.chat_message("user").write(f"{prompt}")
    print(f"-----------------> 调用AI大模型，提示词：{prompt}")
    # 保存用户提示词
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 与AI大模型交互
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
             {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.nature)},
           *st.session_state.messages
        ],
        stream=True
    )

    # 输出大模型返回的内容(非流式输出的解析方式)1
    # print(f"----------------------大模型返回的内容是：{response.choices[0].message.content}")
    # st.chat_message("assistant").write(f"{response.choices[0].message.content}")

    # 输出大模型返回的内容(流式输出的解析方式)，chunk数据包 
    # 创建一个空的容器，用于展示大模型返回的内容
    response_message = st.empty()
    # 创建一个字符串存放大模型返回的内容
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            # 处理chunk数据包，提取一个response的内容
            content = chunk.choices[0].delta.content
            # 把单次内容加到full_response中去
            full_response += content
            # 将full_response写入空的容器
            response_message.chat_message("assistant").write(full_response)

    # 保存大模型返回的内容
    st.session_state.messages.append({"role": "assistant", "content": full_response})
