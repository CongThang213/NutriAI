import React, { useState, useEffect, useRef } from 'react';
import {
  Bot,
  User,
  Send,
  Sparkles,
  RefreshCw,
  BookOpen,
  Trash2,
  Clock,
  Tag,
  Zap,
  Info,
  ChevronRight,
  MessageSquare,
  AlertCircle,
  CheckCircle2,
} from 'lucide-react';
import PageTransition from '../components/PageTransition';
import {
  sendChatMessageApi,
  getChatHistoryApi,
  getChatKeywordsApi,
  getChatHealthApi,
  getApiErrorMessage,
} from '../api/chatApi';

const QUICK_PROMPTS = [
  'Phở bò có bao nhiêu calo và protein?',
  'Tôi muốn giảm cân thì nên ăn thâm hụt calo thế nào?',
  'Gợi ý thực đơn giàu đạm cho người tập thể thao',
  'Ức gà có những giá trị dinh dưỡng gì nổi bật?',
  'Mỗi ngày tôi nên uống bao nhiêu lít nước?',
];

// Hiển thị **chữ đậm** trong câu trả lời của AI (không dùng dangerouslySetInnerHTML)
const renderBold = (text) =>
  String(text ?? '')
    .split(/(\*\*[^*]+\*\*)/g)
    .map((part, i) =>
      part.startsWith('**') && part.endsWith('**') && part.length > 4 ? (
        <strong key={i}>{part.slice(2, -2)}</strong>
      ) : (
        part
      )
    );

const ChatPage = () => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [sessionId, setSessionId] = useState(() => `session_${Date.now()}`);
  const [isSending, setIsSending] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);
  const [recentHistory, setRecentHistory] = useState([]);
  const [keywords, setKeywords] = useState([]);
  const [healthStatus, setHealthStatus] = useState(null);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isSending]);

  // Load chat history, keywords, and health on mount
  useEffect(() => {
    loadChatMetadata();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const loadChatMetadata = async () => {
    try {
      const [historyData, keywordsData, healthData] = await Promise.allSettled([
        getChatHistoryApi({ limit: 15 }),
        getChatKeywordsApi({ limit: 10 }),
        getChatHealthApi(),
      ]);

      if (historyData.status === 'fulfilled' && Array.isArray(historyData.value)) {
        setRecentHistory(historyData.value);
        // If current session has no messages, populate from most recent history
        if (historyData.value.length > 0 && messages.length === 0) {
          const formatted = [];
          // Take up to 6 recent items in chronological order
          const recentItems = [...historyData.value].reverse().slice(-6);
          recentItems.forEach((item) => {
            formatted.push({
              id: `hist_q_${item.history_id}`,
              sender: 'user',
              text: item.message,
              time: item.created_at,
            });
            formatted.push({
              id: `hist_a_${item.history_id}`,
              sender: 'bot',
              text: item.response,
              sources: item.ai_sources || [],
              keywords: item.keywords || [],
              time: item.created_at,
              processingTimeMs: item.processing_time_ms,
            });
          });
          setMessages(formatted);
          if (historyData.value[0]?.session_id) {
            setSessionId(historyData.value[0].session_id);
          }
        }
      }

      if (keywordsData.status === 'fulfilled' && Array.isArray(keywordsData.value?.keywords)) {
        setKeywords(keywordsData.value.keywords);
      }

      if (healthData.status === 'fulfilled') {
        setHealthStatus(healthData.value);
      }
    } catch (err) {
      console.warn('Lỗi khi tải metadata chat:', err);
    }
  };

  const handleSendMessage = async (textToSend) => {
    const question = (typeof textToSend === 'string' ? textToSend : inputValue).trim();
    if (!question || isSending) return;

    setErrorMessage(null);
    const userMessageId = `msg_user_${Date.now()}`;
    const newMessages = [
      ...messages,
      {
        id: userMessageId,
        sender: 'user',
        text: question,
        time: new Date().toISOString(),
      },
    ];

    setMessages(newMessages);
    setInputValue('');
    setIsSending(true);

    try {
      const result = await sendChatMessageApi({
        question,
        session_id: sessionId,
        top_k: 3,
      });

      const botMessageId = `msg_bot_${Date.now()}`;
      setMessages((prev) => [
        ...prev,
        {
          id: botMessageId,
          sender: 'bot',
          text: result.answer,
          sources: result.sources || [],
          keywords: result.keywords || [],
          processingTimeMs: result.processing_time_ms,
          time: result.created_at || new Date().toISOString(),
        },
      ]);

      if (result.session_id) {
        setSessionId(result.session_id);
      }

      // Refresh recent keywords and history
      getChatKeywordsApi({ limit: 10 })
        .then((kw) => kw?.keywords && setKeywords(kw.keywords))
        .catch(() => {});
      getChatHistoryApi({ limit: 15 })
        .then((h) => Array.isArray(h) && setRecentHistory(h))
        .catch(() => {});
    } catch (err) {
      console.error('Lỗi khi gửi tin nhắn chat:', err);
      setErrorMessage(getApiErrorMessage(err, 'Không thể nhận phản hồi từ AI. Vui lòng thử lại.'));
    } finally {
      setIsSending(false);
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleStartNewSession = () => {
    setSessionId(`session_${Date.now()}`);
    setMessages([]);
    setErrorMessage(null);
    inputRef.current?.focus();
  };

  const handleQuickPromptClick = (prompt) => {
    handleSendMessage(prompt);
  };

  return (
    <PageTransition>
      <div className="max-w-7xl mx-auto space-y-6 pb-12 animate-fadeIn">
        {/* Top Header */}
        <div className="bg-white/90 border border-slate-200/90 rounded-3xl p-6 shadow-xl backdrop-blur-sm flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center text-white shadow-lg shadow-emerald-500/20">
              <Bot size={26} />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xl sm:text-2xl font-bold text-slate-800 tracking-tight">
                  Trợ lý Dinh dưỡng AI
                </h1>
                <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                  RAG Trực tuyến
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                Tư vấn thực đơn khoa học, calo và dinh dưỡng dựa trên kho kiến thức chuẩn y khoa
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5 self-start sm:self-auto">
            <button
              type="button"
              onClick={handleStartNewSession}
              className="flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-semibold bg-cream hover:bg-slate-100 text-slate-600 hover:text-slate-900 border border-slate-200 transition-all shadow-sm"
              title="Xóa phiên hiện tại và bắt đầu hội thoại mới"
            >
              <RefreshCw size={14} className={isSending ? 'animate-spin' : ''} />
              <span>Phiên mới</span>
            </button>
          </div>
        </div>

        {/* Main Grid: Chat Conversation + Knowledge Sidebar */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Main Chat Box (8 cols) */}
          <div className="lg:col-span-8 flex flex-col bg-white border border-slate-200 rounded-3xl shadow-xl overflow-hidden h-[680px]">
            {/* Conversation Messages Container */}
            <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-5 custom-scrollbar">
              {messages.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-center p-6 space-y-6">
                  <div className="w-16 h-16 rounded-3xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-600">
                    <Sparkles size={32} />
                  </div>
                  <div className="max-w-md space-y-2">
                    <h3 className="text-base font-bold text-slate-800">
                      Xin chào! Tôi có thể giúp gì cho chế độ ăn của bạn hôm nay?
                    </h3>
                    <p className="text-xs text-slate-500 leading-relaxed">
                      Đặt câu hỏi về lượng calo của các món ăn Việt Nam, lời khuyên giảm cân an toàn, hoặc nhu cầu đạm theo mục tiêu thể hình.
                    </p>
                  </div>

                  {/* Suggestion Chips */}
                  <div className="w-full max-w-lg space-y-2 pt-2">
                    <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider text-left">
                      Câu hỏi gợi ý:
                    </p>
                    <div className="flex flex-col gap-2">
                      {QUICK_PROMPTS.map((prompt, idx) => (
                        <button
                          key={idx}
                          type="button"
                          onClick={() => handleQuickPromptClick(prompt)}
                          className="flex items-center justify-between p-3 rounded-2xl bg-cream/80 hover:bg-slate-100/80 border border-slate-200/80 text-left text-xs text-slate-600 hover:text-slate-900 transition-all group shadow-sm"
                        >
                          <span>{prompt}</span>
                          <ChevronRight size={14} className="text-slate-500 group-hover:text-emerald-600 transition-colors" />
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`flex gap-3 ${
                      msg.sender === 'user' ? 'justify-end' : 'justify-start'
                    }`}
                  >
                    {msg.sender === 'bot' && (
                      <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center text-white shrink-0 mt-0.5 shadow-md shadow-emerald-500/10">
                        <Bot size={16} />
                      </div>
                    )}

                    <div
                      className={`max-w-[85%] sm:max-w-[75%] rounded-2xl p-4 shadow-sm space-y-3 ${
                        msg.sender === 'user'
                          ? 'bg-emerald-600 text-white rounded-tr-none'
                          : 'bg-cream border border-slate-200/90 text-slate-700 rounded-tl-none'
                      }`}
                    >
                      <div className="text-xs sm:text-sm leading-relaxed whitespace-pre-wrap break-words">
                        {renderBold(msg.text)}
                      </div>

                      {/* Bot Message Sources / Citations */}
                      {msg.sender === 'bot' && msg.sources && msg.sources.length > 0 && (
                        <div className="pt-2 border-t border-slate-200/80 space-y-1.5">
                          <div className="flex items-center gap-1.5 text-[11px] font-semibold text-emerald-600">
                            <BookOpen size={12} />
                            <span>Tài liệu tham chiếu (RAG Knowledge):</span>
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {msg.sources.map((src, i) => (
                              <span
                                key={i}
                                className="inline-flex items-center gap-1 px-2 py-0.5 rounded-lg text-[10px] bg-slate-100/80 text-slate-600 border border-slate-200/60"
                                title={`Độ tương quan: ${Math.round((src.relevance_score || 0) * 100)}%`}
                              >
                                <span>{src.title}</span>
                                {src.relevance_score && (
                                  <span className="text-emerald-600 font-bold">
                                    {Math.round(src.relevance_score * 100)}%
                                  </span>
                                )}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Footer Info: Processing time & tags */}
                      <div className="flex items-center justify-between text-[10px] text-slate-500 pt-1">
                        <div className="flex items-center gap-2">
                          {msg.processingTimeMs != null && (
                            <span className="inline-flex items-center gap-1 text-slate-500">
                              <Zap size={10} className="text-amber-700" />
                              {msg.processingTimeMs}ms
                            </span>
                          )}
                          {msg.keywords && msg.keywords.length > 0 && (
                            <div className="hidden sm:flex items-center gap-1">
                              {msg.keywords.slice(0, 3).map((kw, i) => (
                                <span key={i} className="text-slate-500">
                                  #{kw}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                        {msg.time && (
                          <span className="text-[10px] opacity-70">
                            {new Date(msg.time).toLocaleTimeString('vi-VN', {
                              hour: '2-digit',
                              minute: '2-digit',
                            })}
                          </span>
                        )}
                      </div>
                    </div>

                    {msg.sender === 'user' && (
                      <div className="w-8 h-8 rounded-xl bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-600 shrink-0 mt-0.5">
                        <User size={16} />
                      </div>
                    )}
                  </div>
                ))
              )}

              {/* Typing indicator */}
              {isSending && (
                <div className="flex gap-3 justify-start animate-fadeIn">
                  <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center text-white shrink-0 mt-0.5">
                    <Bot size={16} />
                  </div>
                  <div className="bg-cream border border-slate-200 rounded-2xl rounded-tl-none p-4 shadow-sm flex items-center gap-2 text-xs text-slate-500">
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" style={{ animationDelay: '0ms' }} />
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" style={{ animationDelay: '150ms' }} />
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" style={{ animationDelay: '300ms' }} />
                    <span className="ml-1">Đang truy xuất kiến thức dinh dưỡng...</span>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* Error Banner */}
            {errorMessage && (
              <div className="px-4 py-2.5 bg-rose-500/10 border-t border-rose-500/20 text-rose-600 text-xs flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <AlertCircle size={14} />
                  <span>{errorMessage}</span>
                </div>
                <button
                  type="button"
                  onClick={() => setErrorMessage(null)}
                  className="text-rose-600 hover:text-slate-900"
                >
                  ✕
                </button>
              </div>
            )}

            {/* Quick Suggestion Pills */}
            <div className="px-4 py-2 bg-cream/60 border-t border-slate-200/80 flex items-center gap-2 overflow-x-auto no-scrollbar">
              <span className="text-[10px] font-semibold text-slate-500 shrink-0">Gợi ý:</span>
              {QUICK_PROMPTS.slice(0, 3).map((prompt, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => handleQuickPromptClick(prompt)}
                  disabled={isSending}
                  className="px-2.5 py-1 rounded-lg text-[11px] bg-slate-100/70 hover:bg-slate-100 text-slate-600 hover:text-slate-900 shrink-0 border border-slate-200/50 transition-colors disabled:opacity-50"
                >
                  {prompt}
                </button>
              ))}
            </div>

            {/* Input Form */}
            <div className="p-4 bg-cream border-t border-slate-200">
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  handleSendMessage();
                }}
                className="flex items-center gap-2"
              >
                <input
                  ref={inputRef}
                  type="text"
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Hỏi về món ăn, calo, protein, hoặc chế độ giảm cân..."
                  disabled={isSending}
                  className="flex-1 bg-white border border-slate-200 focus:border-emerald-500/50 focus:ring-1 focus:ring-emerald-500/30 rounded-2xl px-4 py-3 text-xs sm:text-sm text-slate-800 placeholder-slate-400 outline-none transition-all disabled:opacity-60"
                />

                <button
                  type="submit"
                  disabled={isSending || !inputValue.trim()}
                  className="px-4 py-3 rounded-2xl bg-emerald-500 hover:bg-emerald-600 active:bg-emerald-700 text-white font-semibold text-xs transition-all flex items-center gap-2 shadow-md shadow-emerald-500/20 disabled:opacity-50 disabled:cursor-not-allowed shrink-0"
                >
                  {isSending ? (
                    <RefreshCw size={16} className="animate-spin" />
                  ) : (
                    <Send size={16} />
                  )}
                  <span className="hidden sm:inline">Gửi</span>
                </button>
              </form>
            </div>
          </div>

          {/* Right Sidebar: Context, History & Keywords (4 cols) */}
          <div className="lg:col-span-4 space-y-6">
            {/* System Status Card */}
            <div className="bg-white border border-slate-200 rounded-3xl p-5 shadow-xl space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-200">
                <span className="text-xs font-bold text-slate-800 flex items-center gap-2">
                  <Zap size={14} className="text-amber-700" />
                  Hạ tầng AI Dinh dưỡng
                </span>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                  {healthStatus?.status === 'healthy' ? 'Hoạt động tốt' : 'Sẵn sàng'}
                </span>
              </div>

              <div className="space-y-2.5 text-xs">
                <div className="flex items-center justify-between text-slate-500">
                  <span>Mô hình Sinh câu trả lời:</span>
                  <span className="font-semibold text-slate-700">Gemini / NutriAI RAG</span>
                </div>
                <div className="flex items-center justify-between text-slate-500">
                  <span>Vector Database:</span>
                  <span className="font-semibold text-slate-700">Qdrant (Cosine 384D)</span>
                </div>
                <div className="flex items-center justify-between text-slate-500">
                  <span>Dữ liệu vector hóa:</span>
                  <span className="font-semibold text-emerald-600">933 thực phẩm &amp; tài liệu</span>
                </div>
                <div className="flex items-center justify-between text-slate-500">
                  <span>Cá nhân hóa mục tiêu:</span>
                  <span className="font-semibold text-slate-700">Bật (Tự động đồng bộ)</span>
                </div>
              </div>
            </div>

            {/* Keyword Cloud Card */}
            {keywords.length > 0 && (
              <div className="bg-white border border-slate-200 rounded-3xl p-5 shadow-xl space-y-3">
                <h3 className="text-xs font-bold text-slate-800 flex items-center gap-2">
                  <Tag size={14} className="text-emerald-600" />
                  Từ khóa bạn quan tâm
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {keywords.map((kw, idx) => (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => handleSendMessage(`Cho tôi biết thêm về ${kw.keyword || kw}`)}
                      className="px-2.5 py-1 rounded-xl text-[11px] bg-cream hover:bg-emerald-500/20 text-slate-600 hover:text-emerald-600 border border-slate-200 hover:border-emerald-500/30 transition-all flex items-center gap-1"
                    >
                      <span>#{kw.keyword || kw}</span>
                      {kw.count && (
                        <span className="text-[10px] text-slate-500 font-bold">
                          ({kw.count})
                        </span>
                      )}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Recent History Card */}
            <div className="bg-white border border-slate-200 rounded-3xl p-5 shadow-xl space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold text-slate-800 flex items-center gap-2">
                  <MessageSquare size={14} className="text-blue-600" />
                  Lịch sử hội thoại gần đây
                </h3>
                {recentHistory.length > 0 && (
                  <span className="text-[10px] text-slate-500">
                    {recentHistory.length} câu hỏi
                  </span>
                )}
              </div>

              {recentHistory.length === 0 ? (
                <div className="p-4 text-center text-xs text-slate-500 bg-cream/60 rounded-2xl border border-slate-200/60">
                  Chưa có lịch sử câu hỏi nào.
                </div>
              ) : (
                <div className="space-y-2 max-h-56 overflow-y-auto custom-scrollbar pr-1">
                  {recentHistory.slice(0, 5).map((item) => (
                    <button
                      key={item.history_id}
                      type="button"
                      onClick={() => handleSendMessage(item.message)}
                      className="w-full text-left p-2.5 rounded-xl bg-cream/70 hover:bg-slate-100/80 border border-slate-200/70 text-xs text-slate-600 hover:text-slate-900 transition-all space-y-1 block group"
                    >
                      <div className="font-medium truncate group-hover:text-emerald-600">
                        {item.message}
                      </div>
                      <div className="text-[10px] text-slate-500 flex items-center justify-between">
                        <span className="truncate max-w-[160px]">{item.response}</span>
                        {item.created_at && (
                          <span className="shrink-0 text-[9px]">
                            {new Date(item.created_at).toLocaleDateString('vi-VN')}
                          </span>
                        )}
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </PageTransition>
  );
};

export default ChatPage;
