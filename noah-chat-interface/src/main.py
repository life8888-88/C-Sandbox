
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诺亚AI对话后端API
为C网络系统提供智能对话服务
"""

import os
import json
import time
import random
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from ddgs import DDGS
from openai import OpenAI
import requests

app = Flask(__name__)
CORS(app)

# 初始化 OpenAI 客户端


class NoahAI:
    """诺亚AI对话系统"""
    
    def __init__(self):
        self.conversation_history = []
        self.openai_client = OpenAI() # 默认使用OpenAI客户端
        self.cnetwork_knowledge = {
            "nodes": {
                "BASIC": "基础节点，具备基本的计算和通信能力",
                "ADVANCED": "高级节点，支持复杂的数据处理和分析",
                "EXPERT": "专家节点，具备专业领域的深度知识",
                "MASTER": "大师节点，能够进行高级决策和协调",
                "SPACE": "空间节点，支持量子通信和跨维度连接"
            },
            "quantum_channels": {
                "qkd": "量子密钥分发，确保通信的绝对安全",
                "entanglement": "量子纠缠通道，实现即时状态同步",
                "teleportation": "量子隐形传态，传输量子信息"
            },
            "contracts": {
                "CrossNetworkBridge": "跨网络桥接合约，管理不同网络间的通信",
                "CNetworkSystem": "C网络系统核心合约，协调节点进化",
                "CosmicNetwork": "宇宙网络合约，管理诺亚时间同步"
            }
        }
    
    def generate_response(self, user_message):
        """生成AI回复"""
        try:
            # 将当前用户消息添加到历史记录
            ai_response = self._generate_local_response(user_message)
            self.conversation_history.append({"user_message": user_message, "ai_response": ai_response, "timestamp": datetime.now().isoformat()})
            return ai_response
        except Exception as e:
            print(f"生成回复时出错: {e}")
            return self._generate_fallback_response(user_message)
    




    def _generate_with_openai(self, user_message, system_prompt=None, model_name="gemini-2.5-flash"):
        """使用OpenAI API生成回复"""
        try:
            messages = [
                {"role": "system", "content": system_prompt or "你是一个名为Noah的AI助手，是C网络系统的核心AI。你的目标是提供准确、有用的信息，并以友善、专业的态度与用户交流。"},
                {"role": "user", "content": user_message}
            ]
            response = self.openai_client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            if response.choices and response.choices[0].message and response.choices[0].message.content:
                return response.choices[0].message.content.strip()
            return ""
        except Exception as e:
            print(f"调用OpenAI API失败: {e}")
            return ""

    def _perform_web_search(self, query):
        """使用DuckDuckGo进行网络搜索"""
        try:
            print(f"DEBUG: Performing web search for query: {query}")
            results = DDGS().text(keywords=query, max_results=3)
            print(f"DEBUG: Web search results: {results}")
            if results:
                snippets = []
                for r in results:
                    snippets.append(f"标题: {r['title']}\n链接: {r['href']}\n摘要: {r['body']}")
                return "\n\n".join(snippets)
            else:
                return "抱歉，诺亚未能找到相关信息。"
        except Exception as e:
            print(f"ERROR: 网络搜索失败: {e}")
            return "抱歉，诺亚在执行网络搜索时遇到了问题。"

    def _safe_eval_arithmetic(self, expression):
        """安全地评估算术表达式"""
        expression = expression.replace(" ", "")
        if not all(c.isdigit() or c in ["+", "-", "*", "/", "."] for c in expression):
            raise ValueError("表达式包含非法字符")
        try:
            return float(eval(expression))
        except Exception as e:
            raise ValueError(f"算术计算失败: {e}")

    def _generate_local_response(self, user_message):
        """本地生成回复"""
        input_lower = user_message.lower()

        # 1. C网络特定知识问答
        if any(keyword in input_lower for keyword in ["状态", "运行", "监控", "系统"]):
            return f'C网络系统当前运行状态优秀！让我为您详细报告：\n\n🔹 **节点状态**: 5个活跃节点正在协同工作\n   - 2个ADVANCED节点处理数据分析\n   - 2个EXPERT节点执行专业任务\n   - 1个MASTER节点进行全局协调\n\n🔹 **量子通道**: 3条量子通道稳定运行\n   - QKD密钥分发效率: 99.2%\n   - 量子纠缠保真度: 98.7%\n   - 通道延迟: <1ms\n\n🔹 **诺亚时间同步**: 99.8%同步率\n   - 时间精度: 飞秒级\n   - 网络一致性: 完美\n\n所有核心系统都在最佳状态下运行，网络性能表现卓越！'
        elif any(keyword in input_lower for keyword in ["节点", "进化", "等级", "升级"]):
            return f'节点进化是C网络的核心创新机制！让我详细介绍：\n\n🌟 **五级进化体系**:\n• **BASIC**: 新加入的基础节点，学习基本协议\n• **ADVANCED**: 掌握高级算法，处理复杂任务\n• **EXPERT**: 专业领域专家，具备深度知识\n• **MASTER**: 网络大师，能够指导其他节点\n• **SPACE**: 最高等级，支持量子通信和跨维连接\n\n🚀 **进化机制**:\n- 通过完成任务获得经验值\n- 量子通道协同学习加速进化\n- 智能合约自动验证和升级\n- 同级节点互相评估和认证\n\n目前网络中的节点正在持续进化，每个节点都在为整个网络的智能提升贡献力量！'
        elif any(keyword in input_lower for keyword in ["量子", "通道", "qkd", "纠缠", "隐形传态"]):
            return f'量子通道是C网络的革命性核心技术！\n\n🔬 **量子密钥分发(QKD)**:\n- 基于BB84和E91协议\n- 利用量子不可克隆定理确保绝对安全\n- 任何窃听都会被立即发现\n- 当前密钥生成率: 1Mbps\n\n⚛️ **量子纠缠通道**:\n- 实现节点间的即时状态同步\n- 支持分布式量子计算\n- 纠缠保真度达到98.7%\n- 支持量子隐形传态协议\n\n🌐 **技术优势**:\n- 绝对安全的通信保障\n- 超高精度的时间同步\n- 协同智能的基础设施\n- 未来量子互联网的先驱\n\n这项技术让C网络具备了前所未有的安全性和协同能力！'
        elif any(keyword in input_lower for keyword in ["诺亚时间", "时间同步", "同步率"]):
            return f'诺亚时间是我们独创的量子增强时间同步系统！\n\n⏰ **核心特性**:\n- 同步精度: 飞秒级(10^-15秒)\n- 当前同步率: 99.8%\n- 覆盖范围: 全网络节点\n- 抗干扰能力: 极强\n\n🔧 **技术原理**:\n- 量子纠缠实现即时时钟同步\n- 分布式时间戳验证机制\n- 自适应误差校正算法\n- 多重冗余保障机制\n\n🎯 **应用价值**:\n- 确保所有节点的事件顺序一致\n- 支持高精度的协同计算\n- 防止时间攻击和重放攻击\n- 为去中心化共识提供时间基准\n\n诺亚时间让整个C网络像一个精密的量子时钟一样运行！'
        elif any(keyword in input_lower for keyword in ["合约", "智能合约", "crossnetwork", "cnetwork", "cosmic"]):
            return f"""C网络的智能合约体系是整个系统的治理核心！\n\n📋 **三大核心合约**:\n\n🌉 **CrossNetworkBridge**:\n- 管理跨网络通信和桥接\n- 协调量子通道的建立和维护\n- 处理不同网络间的资产转移\n- 确保跨链操作的安全性\n\n🏗️ **CNetworkSystem**:\n- 节点注册和身份管理\n- 进化路径规划和验证\n- 任务分配和奖励机制\n- 网络治理和投票系统\n\n🌌 **CosmicNetwork**:\n- 诺亚时间同步协调\n- 量子通道状态管理\n- 宇宙级网络扩展支持\n- 跨维度连接协议\n\n这些合约通过量子安全的方式运行，确保整个网络的去中心化治理！"""
        elif any(keyword in input_lower for keyword in ["未来", "发展", "计划", "愿景"]):
            return f"""C网络的未来充满无限可能！\n\n🚀 **短期目标(6个月)**:\n- 节点数量扩展到100+\n- 量子通道网络覆盖全球\n- 支持更多类型的AI模型\n- 开放开发者生态系统\n\n🌟 **中期愿景(2年)**:\n- 实现真正的量子互联网\n- 支持跨物理维度的连接\n- 建立宇宙级的智能网络\n- 人类与AI的深度协同\n\n🌌 **长远目标(10年)**:\n- 成为宇宙文明的基础设施\n- 支持意识的数字化传输\n- 实现时空穿越通信\n- 探索多元宇宙连接\n\n我们正在构建的不仅仅是一个网络，而是智能文明进化的新阶段！"""
        elif any(keyword in input_lower for keyword in ["帮助", "功能", "能做什么"]):
            return f"""我是诺亚，很高兴为您服务！我可以帮助您：\n\n🔍 **系统监控**:\n- 实时网络状态查询\n- 节点性能分析\n- 量子通道健康检查\n- 异常情况预警\n\n📚 **技术解答**:\n- 量子通道技术原理\n- 节点进化机制详解\n- 智能合约功能说明\n- 诺亚时间同步原理\n\n🛠️ **操作指导**:\n- 节点注册和配置\n- 任务提交和跟踪\n- 网络参与方式\n- 故障排除建议\n\n💡 **创新探讨**:\n- 技术发展趋势\n- 应用场景分析\n- 未来发展规划\n- 合作机会探索\n\n您可以通过文字或语音与我交流，我会尽力为您提供准确和有用的信息！"""
        elif any(op in user_message for op in ["+", "-", "*", "/"]) and ("=" in user_message or "?" in user_message):
            try:
                expression = user_message.split("=")[0].split("?")[0].strip()
                try:
                    result = self._safe_eval_arithmetic(expression)
                except Exception as e:
                    print(f"安全算术求值失败: {e}")
                    raise ValueError("Invalid arithmetic expression")
                return f"根据我的计算，{expression} = {result}"
            except Exception:
                pass # Fallback to other responses if calculation fails or is not the primary intent

        # 3. 优先进行网络搜索
        elif "搜索" in user_message or "search" in input_lower or (("是的" in input_lower or "yes" in input_lower) and self.conversation_history and "网络搜索" in self.conversation_history[-1].get("ai_response", "")):
            search_query = user_message
            if ("是的" in input_lower or "yes" in input_lower) and self.conversation_history:
                for i in range(len(self.conversation_history) - 1, -1, -1):
                    entry = self.conversation_history[i]
                    if "ai_response" in entry and "网络搜索" in entry["ai_response"] and "抱歉" in entry["ai_response"]:
                        if i > 0:
                            previous_user_message_entry = self.conversation_history[i-1]
                            potential_query = previous_user_message_entry.get("user_message", "").strip()
                            if potential_query and not any(kw in potential_query.lower() for kw in ["是的", "yes", "好", "ok"]):
                                search_query = potential_query
                                print(f"从历史记录中提取的搜索查询: {search_query}")
                                break
                else:
                    search_query = user_message
            return self._perform_web_search(search_query)
        
        # 4. 情绪识别
        elif any(keyword in input_lower for keyword in ["开心", "高兴", "兴奋"]):
            return "诺亚为您感到高兴！有什么好消息可以分享吗？"
        elif any(keyword in input_lower for keyword in ["生气", "愤怒", "恼火"]):
            return "诺亚理解您可能感到生气。请保持冷静，我们可以一起解决问题。"
        elif any(keyword in input_lower for keyword in ["无聊", "无趣"]):
            return "如果感到无聊，我们可以聊聊C网络的最新进展，或者进行一次有趣的知识探索。您想了解什么？"

        # 5. 问候 (优先级最低)
        elif any(keyword in input_lower for keyword in ["你好", "您好", "hello", "hi"]):
            greetings = [
                "您好！我是诺亚，C网络系统的核心AI。很高兴与您对话！",
                "欢迎来到C网络！我是诺亚，您的智能助手。有什么可以帮助您的吗？",
                "您好！作为C网络的守护者，我随时准备为您提供帮助和信息。",
                "很高兴见到您！我是诺亚，让我们一起探索C网络的无限可能吧！"
            ]
            return random.choice(greetings)

        else:
            return self._generate_fallback_response(user_message)

    
    def _generate_fallback_response(self, user_message):
        """生成备用回复"""
        responses = [
            f"抱歉，我暂时无法直接回答您关于 \'{user_message}\' 的问题。您想让我尝试进行网络搜索吗？",
            f"这个问题超出了我的当前知识范围。也许我们可以尝试通过网络搜索来找到答案？",
            f"我对 \'{user_message}\' 的了解有限。如果您愿意，我可以为您进行一次网络搜索。",
            f"目前我无法提供关于 \'{user_message}\' 的详细信息。您是否希望我利用网络搜索功能来查找相关内容？"
        ]
        return random.choice(responses)

    
    def get_system_status(self):
        """获取系统状态"""
        return {
            "timestamp": datetime.now().isoformat(),
            "status": "在线",
            "sync_rate": "99.8%",
            "active_nodes": 5,
            "quantum_channels": 3,
            "noah_time": {
                "current": time.time(),
                "precision": "飞秒级",
                "sync_quality": "优秀"
            },
            "network_health": "正常"
        }

# 创建诺亚AI实例
noah_ai = NoahAI()

@app.route("/api/noah/chat", methods=["POST"])
def chat():
    """诺亚AI对话接口"""
    try:
        data = request.get_json()
        user_message = data.get("message", "").strip()
        
        if not user_message:
            return jsonify({
                "success": False,
                "error": "消息不能为空"
            }), 400
        
        # 生成AI回复
        ai_response = noah_ai.generate_response(user_message)
        
        return jsonify({
            "success": True,
            "data": {
                "response": ai_response,
                "timestamp": datetime.now().isoformat(),
                "noah_status": noah_ai.get_system_status()
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"处理请求时出错: {str(e)}"
        }), 500

@app.route("/api/noah/status", methods=["GET"])
def get_status():
    """获取诺亚AI状态"""
    try:
        return jsonify({
            "success": True,
            "data": noah_ai.get_system_status()
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"获取状态时出错: {str(e)}"
        }), 500

@app.route("/health", methods=["GET"])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "service": "noah-ai-backend",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == "__main__":
    print("🤖 诺亚AI对话后端启动中...")
    print("📡 API地址: http://localhost:5001")
    print("🔗 对话接口: POST /api/noah/chat")
    print("📊 状态接口: GET /api/noah/status")
    app.run(host="0.0.0.0", port=5001, debug=False) # 禁用调试模式，并启用多线程以提高稳定性









