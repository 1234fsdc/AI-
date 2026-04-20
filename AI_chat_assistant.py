
"""
    {st.session_state 就是给你的应用保存的工具，让页面刷新，数据不会丢失。}
    {st.chat_message：负责怎么显示聊天框（头像、角色、气泡）}
    {要做表单、填信息 → 用 text_input}
    {要做聊天、对话机器人 → 用 chat_input}
"""



import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json



# 数字页面的配置项
st.set_page_config(
    page_title="AI智能助手",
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

# 生成会话唯一标识
def generate_session():
    return datetime.now().strftime("%Y%m%d_%H-%M-%S")

# 保存会话数据
def save_session():
    if st.session_state.current_session:
        # session_state中还有还很多其他的数据，因此要创建一个新的会话对象来存放会话数据
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "messages": st.session_state.messages,
            "current_session": st.session_state.current_session 
        }
        # 创建一个session文件夹，如果不存在则创建，存在则覆盖
        session_dir = os.path.join(os.path.dirname(__file__), "session")
        if not os.path.exists(session_dir):
            os.makedirs(session_dir)
        # 保存会话数据到文件
        file_path = os.path.join(session_dir, f"{st.session_state.current_session}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

#加载全部会话信息
def load_sessions():
    session_list = []
    session_dir = os.path.join(os.path.dirname(__file__), "session")
    if os.path.exists(session_dir):
        for session in os.listdir(session_dir):
            # 只需要以.json结尾的文件
            if session.endswith(".json"):
                # 字符串.replace(要删掉的内容, 替换成什么),把 .json 替换成空（空字符串）= 直接删除
                session_list.append(session.replace(".json", ""))
    session_list.sort(reverse=True)
    return session_list

# 加载指定会话信息
def load_session(session):
    try:
        session_dir = os.path.join(os.path.dirname(__file__), "session", f"{session}.json")
        # 判断文件是否存在
        if os.path.exists(session_dir):
            # 读取文件内容，session_data的数据是一个字典，包含nick_name、nature、messages、current_session等信息
            with open(session_dir, "r", encoding="utf-8") as f:
                session_data = json.load(f)
                # 从session_data中提取nick_name、nature、messages、current_session等信息
                # 并将它们赋值给session_state中的对应项
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.nature = session_data["nature"]
                st.session_state.messages = session_data["messages"]
                st.session_state.current_session = session_data["current_session"]
    except Exception:
        st.error(f"加载会话信息失败")

# 删除指定会话信息
def delete_session(session):
    try:
        session_dir = os.path.join(os.path.dirname(__file__), "session", f"{session}.json")
        # 判断文件是否存在
        if os.path.exists(session_dir):
            # 删除文件
            os.remove(session_dir)
            # 如果删除的是当前会话，需要更新当前会话
            if session == st.session_state.current_session:
                st.session_state.messages = []
                # 构建新的会话名称
                """
                Streamlit的 st.session_state 是一个特殊的对象，
                它会跟踪应用的状态。当你修改 st.session_state 中的任何值时，
                Streamlit会自动重新运行整个脚本，以反映新的状态。
                """
                st.session_state.current_session = generate_session()             
    except Exception:
        st.error(f"删除会话信息失败")
            
# 标题
st.title("AI智能助手")

# logo,使用 os.path.dirname(__file__) 获取当前脚本所在目录
st.logo(os.path.join(os.path.dirname(__file__), "resource", "logo.png"))

# 初始化助手信息
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小沈"
if "nature" not in st.session_state:
    st.session_state.nature = "言简意赅的助手"

# 系统提示词
system_prompt = "你是助理，名字叫%s，特点是%s，语言简练"


# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session()

# 展示聊天记录
st.text(f"会话名称：{st.session_state.current_session}")
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message['content'])
    # if message["role"] == "user":
    #     st.chat_message("user").write(message['content'])
    # elif message["role"] == "assistant":
    #     st.chat_message("assistant").write(message['content'])

# 左侧的侧边栏,with是上下文管理器
with st.sidebar:
    # 会话信息
    st.subheader("AI控制面板")
    # stretch和父元素宽度一致
    if st.button("新建会话", width="stretch", icon="➕"):
        # 1.保存当前会话信息
        save_session()

        # 2.创建新的会话信息,如果有聊天记录，才创建新的会话
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session()
            save_session()
            st.rerun()

    # 展示历史会话
    st.text("历史会话")
    session_list = load_sessions()
    for session in session_list:
        # 在一行展示，第一个占4个单位，第二个占1个单位
        col1, col2 = st.columns([4, 1])
        with col1:
            if st.button(f"{session}", icon="📄", width="stretch", key=f"load_{session}",type="primary" if session == st.session_state.current_session else "secondary"):
                # 加载会话信息
                load_session(session)
                st.rerun()
        with col2:
            if st.button("", icon="❌️", width="stretch", key=f"delete_{session}"):
                # 删除会话信息
                delete_session(session)
                st.rerun()
    # 分割线
    st.divider()                

    st.subheader("助手信息")
    # 姓名输入框
    nick_name = st.text_input("姓名", value=st.session_state.nick_name)
    st.session_state.nick_name = nick_name

    # 特点输入框
    nature = st.text_area("特点", value=st.session_state.nature)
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
    save_session()
