import time

import dotenv
from langchain_core.messages import HumanMessage, ToolMessage, AIMessage
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict

dotenv.load_dotenv()

from langchain_core.tools import tool
from langchain.chat_models import init_chat_model

from typing import Annotated

import pyttsx3
import speech_recognition as sr

from langgraph.graph import add_messages
from langgraph.graph import StateGraph, START, END

from tools import llm_tools

r = sr.Recognizer()
engine = pyttsx3.init()

llm = init_chat_model("google_genai:gemini-2.5-flash")


class State(TypedDict):
    messages: Annotated[list, add_messages]
    is_listening: bool


builder = StateGraph(State)


# @tool
# def generate_image(prompt: str) -> str:
#     """Generate an image from a text prompt."""
#     save_path = f"{prompt.replace(' ', '_')}.png"
#     msg = f"Image generated and saved at {save_path}"
#     print(msg)
#     return msg
#
#
# @tool
# def generate_video(prompt: str) -> str:
#     """Generate a video from a text prompt."""
#     save_path = f"{prompt.replace(' ', '_')}.mp4"
#     msg = f"Video generated and saved at {save_path}"
#     print(msg)
#     return msg


def agent(state: State):
    ai_response = llm_with_tools.invoke(state["messages"])

    state["messages"].append(ai_response)
    return state


def is_agent_active(state: State) -> bool:
    return state['is_listening']


def speak_response(state: State):
    last_msg = state["messages"][-1]

    if isinstance(last_msg, AIMessage):
        if last_msg.content:
            text = last_msg.content
            print(f"Agent response: {text}")
            engine.say(text)
            engine.runAndWait()
            time.sleep(0.3)

    elif isinstance(last_msg, ToolMessage):
        if last_msg.content:
            text = last_msg.content
            print(f"Agent Tool: {text}")
            engine.say(text)
            engine.runAndWait()
            time.sleep(0.3)

    return state


def deactivate_agent(state: State):
    print("Shutting down")
    engine.say("Shutting down...")
    engine.runAndWait()
    state['is_listening'] = False
    time.sleep(0.3)
    return state


def listen_user(state: State):
    while True:
        with (sr.Microphone() as source):
            print("Listening....")
            r.adjust_for_ambient_noise(source, duration=1)

            try:
                audio = r.listen(source, timeout=10, phrase_time_limit=30)
                text = r.recognize_google(audio)
                print(f"You said: {text}")

                if "stop" in text.lower():
                    state['is_listening'] = False
                else:
                    state["messages"].append(HumanMessage(content=text))

                return state

            except sr.UnknownValueError:
                print("Google Speech Recognition could not understand audio")
                time.sleep(0.5)
            except sr.RequestError as e:
                print(f"Could not request results from Google Speech Recognition service; {e}")
                time.sleep(0.5)

tools = [llm_tools.generate_image, llm_tools.generate_video]
llm_with_tools = llm.bind_tools(tools)

builder.add_node("listen_user", listen_user)
builder.add_node("agent", agent)
builder.add_node("tools", ToolNode(tools))
builder.add_node("speak_response", speak_response)
builder.add_node("end", deactivate_agent)

builder.add_edge(START, "listen_user")

builder.add_conditional_edges(
    "listen_user",
    is_agent_active,
    {
        True: "agent",
        False: "end"
    }
)

builder.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        "__end__": "speak_response"
    }
)

builder.add_edge("tools", "speak_response")

builder.add_edge("speak_response", "listen_user")

builder.add_edge("end", END)

graph = builder.compile()

print("Hello Mahesh, how can I assist you today?")
engine.say("Hello Mahesh, how can I assist you today?")
engine.runAndWait()

graph.invoke({
    "messages": [],
    "is_listening": True
})
