import { useState, useRef, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { ScrollArea } from '@/components/ui/scroll-area.jsx'
import { Separator } from '@/components/ui/separator.jsx'
import { 
  Mic, 
  MicOff, 
  Send, 
  Volume2, 
  VolumeX, 
  Bot, 
  User, 
  Zap,
  Brain,
  Network,
  Clock,
  Settings
} from 'lucide-react'
import './App.css'

// API配置
const API_BASE_URL = 'http://127.0.0.1:5001'

function App() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'ai',
      content: '您好！我是诺亚，C网络系统的人工智能助手。我可以帮助您了解C网络的运行状态、节点进化情况、量子通道技术等。您有什么想了解的吗？',
      timestamp: new Date().toLocaleTimeString()
    }
  ])
  const [inputText, setInputText] = useState('')
  const [isListening, setIsListening] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [noahStatus, setNoahStatus] = useState({
    status: '在线',
    syncRate: '99.8%',
    activeNodes: 5,
    quantumChannels: 3
  })

  const messagesEndRef = useRef(null)
  const recognitionRef = useRef(null)
  const synthRef = useRef(null)

  // 滚动到最新消息
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // 初始化语音识别
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
      recognitionRef.current = new SpeechRecognition()
      recognitionRef.current.continuous = false
      recognitionRef.current.interimResults = false
      recognitionRef.current.lang = 'zh-CN'

      recognitionRef.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript
        setInputText(transcript)
        setIsListening(false)
      }

      recognitionRef.current.onerror = () => {
        setIsListening(false)
      }

      recognitionRef.current.onend = () => {
        setIsListening(false)
      }
    }

    // 初始化语音合成
    if ('speechSynthesis' in window) {
      synthRef.current = window.speechSynthesis
    }

    // 获取初始状态
    fetchNoahStatus()

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
      if (synthRef.current) {
        synthRef.current.cancel()
      }
    }
  }, [])

  // 获取诺亚状态
  const fetchNoahStatus = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/noah/status`)
      if (response.ok) {
        const result = await response.json()
        if (result.success) {
          const status = result.data
          setNoahStatus({
            status: status.status,
            syncRate: status.sync_rate,
            activeNodes: status.active_nodes,
            quantumChannels: status.quantum_channels
          })
        }
      }
    } catch (error) {
      console.error('获取诺亚状态失败:', error)
    }
  }

  // 开始语音识别
  const startListening = () => {
    if (recognitionRef.current && !isListening) {
      setIsListening(true)
      recognitionRef.current.start()
    }
  }

  // 停止语音识别
  const stopListening = () => {
    if (recognitionRef.current && isListening) {
      recognitionRef.current.stop()
      setIsListening(false)
    }
  }

  // 语音播放
  const speakText = (text) => {
    if (synthRef.current && !isSpeaking) {
      const utterance = new SpeechSynthesisUtterance(text)
      utterance.lang = 'zh-CN'
      utterance.rate = 0.9
      utterance.pitch = 1.1
      
      utterance.onstart = () => setIsSpeaking(true)
      utterance.onend = () => setIsSpeaking(false)
      utterance.onerror = () => setIsSpeaking(false)
      
      synthRef.current.speak(utterance)
    }
  }

  // 停止语音播放
  const stopSpeaking = () => {
    if (synthRef.current) {
      synthRef.current.cancel()
      setIsSpeaking(false)
    }
  }

  // 发送消息到后端API
  const sendMessage = async () => {
    if (!inputText.trim() || isLoading) return

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputText.trim(),
      timestamp: new Date().toLocaleTimeString()
    }

    setMessages(prev => [...prev, userMessage])
    setInputText('')
    setIsLoading(true)

    try {
      const response = await fetch(`${API_BASE_URL}/api/noah/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage.content
        })
      })

      if (response.ok) {
        const result = await response.json()
        if (result.success) {
          const aiMessage = {
            id: Date.now() + 1,
            type: 'ai',
            content: result.data.response,
            timestamp: new Date().toLocaleTimeString()
          }

          setMessages(prev => [...prev, aiMessage])
          
          // 更新诺亚状态
          if (result.data.noah_status) {
            const status = result.data.noah_status
            setNoahStatus({
              status: status.status,
              syncRate: status.sync_rate,
              activeNodes: status.active_nodes,
              quantumChannels: status.quantum_channels
            })
          }
          
          // 自动播放AI回复
          setTimeout(() => {
            speakText(result.data.response)
          }, 500)
        } else {
          throw new Error(result.error || '服务器返回错误')
        }
      } else {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

    } catch (error) {
      console.error('发送消息失败:', error)
      const errorMessage = {
        id: Date.now() + 1,
        type: 'ai',
        content: `抱歉，我现在无法回应。错误信息：${error.message}。请检查后端服务是否正常运行。`,
        timestamp: new Date().toLocaleTimeString()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  // 处理回车键发送
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white">
      {/* 头部状态栏 */}
      <div className="border-b border-white/10 bg-black/20 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <Brain className="h-6 w-6 text-purple-400" />
                <h1 className="text-xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                  诺亚 AI 对话界面
                </h1>
              </div>
              <Badge variant="outline" className="border-green-500/50 text-green-400">
                <div className="w-2 h-2 bg-green-400 rounded-full mr-2 animate-pulse"></div>
                {noahStatus.status}
              </Badge>
            </div>
            
            <div className="flex items-center space-x-6 text-sm">
              <div className="flex items-center space-x-2">
                <Network className="h-4 w-4 text-blue-400" />
                <span className="text-gray-300">节点: {noahStatus.activeNodes}</span>
              </div>
              <div className="flex items-center space-x-2">
                <Zap className="h-4 w-4 text-yellow-400" />
                <span className="text-gray-300">量子通道: {noahStatus.quantumChannels}</span>
              </div>
              <div className="flex items-center space-x-2">
                <Clock className="h-4 w-4 text-purple-400" />
                <span className="text-gray-300">同步率: {noahStatus.syncRate}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 主要对话区域 */}
      <div className="container mx-auto px-4 py-6 h-[calc(100vh-80px)] flex flex-col">
        <Card className="flex-1 bg-black/30 border-white/10 backdrop-blur-sm">
          <CardHeader className="pb-4">
            <CardTitle className="flex items-center space-x-2 text-white">
              <Bot className="h-5 w-5 text-purple-400" />
              <span>与诺亚对话</span>
              <Badge variant="outline" className="ml-auto border-blue-500/50 text-blue-400">
                智能后端已连接
              </Badge>
            </CardTitle>
          </CardHeader>
          
          <CardContent className="flex-1 flex flex-col">
            {/* 消息列表 */}
            <ScrollArea className="flex-1 pr-4">
              <div className="space-y-4">
                {messages.map((message) => (
                  <div
                    key={message.id}
                    className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-[80%] rounded-lg p-4 ${
                        message.type === 'user'
                          ? 'bg-purple-600/80 text-white'
                          : 'bg-slate-700/80 text-gray-100'
                      }`}
                    >
                      <div className="flex items-start space-x-2">
                        {message.type === 'ai' && (
                          <Bot className="h-5 w-5 text-purple-400 mt-0.5 flex-shrink-0" />
                        )}
                        {message.type === 'user' && (
                          <User className="h-5 w-5 text-white mt-0.5 flex-shrink-0" />
                        )}
                        <div className="flex-1">
                          <p className="whitespace-pre-wrap">{message.content}</p>
                          <p className="text-xs opacity-70 mt-2">{message.timestamp}</p>
                        </div>
                        {message.type === 'ai' && (
                          <Button
                            size="sm"
                            variant="ghost"
                            className="h-8 w-8 p-0 text-gray-400 hover:text-white"
                            onClick={() => speakText(message.content)}
                            disabled={isSpeaking}
                          >
                            <Volume2 className="h-4 w-4" />
                          </Button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
                
                {isLoading && (
                  <div className="flex justify-start">
                    <div className="bg-slate-700/80 rounded-lg p-4 max-w-[80%]">
                      <div className="flex items-center space-x-2">
                        <Bot className="h-5 w-5 text-purple-400" />
                        <div className="flex space-x-1">
                          <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                          <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                <div ref={messagesEndRef} />
              </div>
            </ScrollArea>

            <Separator className="my-4 bg-white/10" />

            {/* 输入区域 */}
            <div className="space-y-4">
              <div className="flex items-center space-x-2">
                <div className="flex-1 relative">
                  <Input
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="输入消息或点击麦克风使用语音..."
                    className="bg-slate-800/50 border-white/20 text-white placeholder-gray-400 pr-12"
                    disabled={isLoading}
                  />
                  {isListening && (
                    <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
                      <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
                    </div>
                  )}
                </div>
                
                <Button
                  onClick={isListening ? stopListening : startListening}
                  variant={isListening ? "destructive" : "outline"}
                  size="icon"
                  className={`${
                    isListening 
                      ? "bg-red-600 hover:bg-red-700 border-red-600" 
                      : "border-white/20 text-white hover:bg-white/10"
                  }`}
                  disabled={isLoading}
                >
                  {isListening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
                </Button>
                
                <Button
                  onClick={isSpeaking ? stopSpeaking : sendMessage}
                  variant={isSpeaking ? "destructive" : "default"}
                  size="icon"
                  className={`${
                    isSpeaking 
                      ? "bg-red-600 hover:bg-red-700" 
                      : "bg-purple-600 hover:bg-purple-700"
                  }`}
                  disabled={isLoading || (!inputText.trim() && !isSpeaking)}
                >
                  {isSpeaking ? <VolumeX className="h-4 w-4" /> : <Send className="h-4 w-4" />}
                </Button>
              </div>
              
              <div className="text-xs text-gray-400 text-center">
                支持文字输入和语音对话 • 按回车键发送消息 • 后端API: {API_BASE_URL}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default App
