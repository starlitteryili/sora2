#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MiniMax-M2 API 完整功能演示
支持：基本对话、流式响应、工具调用
"""

import json
from openai import OpenAI

# 配置 MiniMax API
API_BASE_URL = "https://api.minimax.io/v1"
API_KEY = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJHcm91cE5hbWUiOiJGUkVERFkgQU5JU1NBIiwiVXNlck5hbWUiOiJGUkVERFkgQU5JU1NBIiwiQWNjb3VudCI6IiIsIlN1YmplY3RJRCI6IjE5ODM3ODg5NDc4ODQ0ODMyODkiLCJQaG9uZSI6IiIsIkdyb3VwSUQiOiIxOTgzNzg4OTQ3ODgwMjg0ODg5IiwiUGFnZU5hbWUiOiIiLCJNYWlsIjoiYW5pc3NhZnJlZGR5NzhAZ21haWwuY29tIiwiQ3JlYXRlVGltZSI6IjIwMjUtMTAtMzEgMTI6MTU6MjUiLCJUb2tlblR5cGUiOjEsImlzcyI6Im1pbmltYXgifQ.DyMbbDR7eOjd4TtdfJ5x7SARabaf1hesQExMw7VxgzHETEuPPsiX97HqJvWtN0fO8q81Uifom88Txhi7yDI5QJcWrVHvKvrzAwarM8Dnz7IuhQEXbt3el47snEhMf2bYk931wGMEeN33608titXW99Otb7na6YfagoJFbW14I44ClVgSsqFBa8Nb_mtN-OVZd92dG7iKw8o91BX3x6z0O2ba6-IcHpBy-j4u4yiK6Qpr7Cl-edIuLn_nbv1oONsr7MrrG3p3ZJeR2khpnijL2fByWVKFsK7fO8sTnAf12kcTpbERZ9VlzlS3tdeBDIBKMJOGOsE4CfhAjd7wxnloTQ"
MODEL_NAME = "MiniMax-M2"

# 初始化客户端
client = OpenAI(
    base_url=API_BASE_URL,
    api_key=API_KEY
)


def demo_basic_conversation():
    """演示1: 基本对话"""
    print("\n" + "="*70)
    print("📝 演示1: 基本对话")
    print("="*70)
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": "用简单的语言解释机器学习是什么"
                }
            ],
            temperature=1.0
        )
        
        result = response.choices[0].message.content
        print(f"\n💬 问题: 用简单的语言解释机器学习是什么")
        print(f"\n🤖 回答:\n{result}")
        print(f"\n✅ 基本对话演示成功！")
        return True
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        return False


def demo_streaming_response():
    """演示2: 流式响应"""
    print("\n" + "="*70)
    print("📝 演示2: 流式响应（实时输出）")
    print("="*70)
    
    try:
        stream = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": "写一首关于春天的诗"
                }
            ],
            stream=True,
            temperature=1.0
        )
        
        print(f"\n💬 问题: 写一首关于春天的诗")
        print(f"\n🤖 回答（流式输出）:\n")
        
        full_content = ""
        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end="", flush=True)
                full_content += content
        
        print(f"\n\n✅ 流式响应演示成功！")
        return True
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        return False


def demo_function_calling():
    """演示3: 工具调用（Function Calling）"""
    print("\n" + "="*70)
    print("📝 演示3: 工具调用（Function Calling）")
    print("="*70)
    
    # 定义工具
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "获取指定城市的天气信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "城市名称，例如：北京、上海"
                        }
                    },
                    "required": ["city"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "calculate",
                "description": "执行数学计算",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "数学表达式，例如：2+2、10*5"
                        }
                    },
                    "required": ["expression"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "search_web",
                "description": "在网络上搜索信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "搜索关键词"
                        }
                    },
                    "required": ["query"]
                }
            }
        }
    ]
    
    try:
        # 测试工具调用
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": "今天北京的天气怎么样？"
                }
            ],
            tools=tools,
            temperature=1.0
        )
        
        print(f"\n💬 问题: 今天北京的天气怎么样？")
        print(f"\n🤖 模型响应:")
        
        message = response.choices[0].message
        
        # 检查是否有工具调用
        if message.tool_calls:
            print(f"\n🔧 检测到工具调用:")
            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                print(f"  → 函数名: {function_name}")
                print(f"  → 参数: {json.dumps(function_args, ensure_ascii=False, indent=2)}")
                
                # 模拟函数执行
                if function_name == "get_weather":
                    city = function_args.get("city")
                    print(f"\n  ✓ 模拟执行: 获取{city}的天气信息")
                    print(f"  → 返回结果: {city}今天晴，温度15-25℃")
        else:
            print(f"\n💬 直接回答: {message.content}")
        
        print(f"\n✅ 工具调用演示成功！")
        return True
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def demo_multi_turn_conversation():
    """演示4: 多轮对话"""
    print("\n" + "="*70)
    print("📝 演示4: 多轮对话")
    print("="*70)
    
    try:
        messages = [
            {"role": "user", "content": "你好，我想了解Python编程"},
        ]
        
        print(f"\n💬 用户: {messages[0]['content']}")
        
        # 第一轮
        response1 = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=1.0
        )
        
        assistant_msg1 = response1.choices[0].message.content
        print(f"\n🤖 助手: {assistant_msg1[:200]}...")
        
        # 添加助手回复到对话历史
        messages.append({"role": "assistant", "content": assistant_msg1})
        
        # 第二轮
        messages.append({"role": "user", "content": "Python适合做什么项目？"})
        print(f"\n💬 用户: {messages[-1]['content']}")
        
        response2 = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=1.0
        )
        
        assistant_msg2 = response2.choices[0].message.content
        print(f"\n🤖 助手: {assistant_msg2[:200]}...")
        
        print(f"\n✅ 多轮对话演示成功！")
        return True
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        return False


def demo_different_temperatures():
    """演示5: 不同temperature参数的效果"""
    print("\n" + "="*70)
    print("📝 演示5: 不同temperature参数的效果")
    print("="*70)
    
    question = "给我讲一个短笑话"
    
    for temp in [0.3, 0.7, 1.0]:
        print(f"\n🌡️ Temperature = {temp}")
        print(f"💬 问题: {question}")
        
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": question}],
                temperature=temp
            )
            
            result = response.choices[0].message.content
            print(f"🤖 回答: {result[:150]}...")
            
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
    
    print(f"\n✅ Temperature演示成功！")
    print(f"💡 说明: temperature越低，回答越稳定；越高，回答越有创意")
    return True


def interactive_chat():
    """演示6: 交互式对话"""
    print("\n" + "="*70)
    print("📝 演示6: 交互式对话（输入'exit'退出）")
    print("="*70)
    
    messages = []
    
    print("\n💡 开始对话！输入你的问题，输入'exit'退出\n")
    
    while True:
        try:
            user_input = input("💬 你: ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ['exit', 'quit', '退出']:
                print("\n👋 再见！")
                break
            
            messages.append({"role": "user", "content": user_input})
            
            # 流式响应
            stream = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                stream=True,
                temperature=1.0
            )
            
            print("\n🤖 助手: ", end="", flush=True)
            
            assistant_content = ""
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    print(content, end="", flush=True)
                    assistant_content += content
            
            print("\n")
            
            messages.append({"role": "assistant", "content": assistant_content})
            
        except KeyboardInterrupt:
            print("\n\n👋 对话已中断")
            break
        except Exception as e:
            print(f"\n❌ 错误: {str(e)}")
            break
    
    return True


def main():
    """主函数 - 运行所有演示"""
    print("\n" + "="*70)
    print("🚀 MiniMax-M2 API 完整功能演示")
    print("="*70)
    print(f"\n📌 API地址: {API_BASE_URL}")
    print(f"📌 模型: {MODEL_NAME}")
    print(f"📌 功能: 基本对话、流式响应、工具调用、多轮对话")
    
    results = {}
    
    # 演示1: 基本对话
    results['basic'] = demo_basic_conversation()
    
    # 演示2: 流式响应
    results['streaming'] = demo_streaming_response()
    
    # 演示3: 工具调用
    results['function_calling'] = demo_function_calling()
    
    # 演示4: 多轮对话
    results['multi_turn'] = demo_multi_turn_conversation()
    
    # 演示5: Temperature参数
    results['temperature'] = demo_different_temperatures()
    
    # 总结
    print("\n" + "="*70)
    print("📊 演示结果总结")
    print("="*70)
    for name, success in results.items():
        status = "✅ 成功" if success else "❌ 失败"
        print(f"  {name}: {status}")
    
    # 询问是否进入交互模式
    print("\n" + "="*70)
    choice = input("\n🤔 是否进入交互式对话模式？(y/n): ").strip().lower()
    if choice == 'y':
        interactive_chat()
    
    print("\n" + "="*70)
    print("🎉 所有演示完成！")
    print("="*70)


if __name__ == "__main__":
    main()

