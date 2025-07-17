import { useState, useRef, useEffect } from "react";
import { Moon, Sun, MessageCircle } from "lucide-react";
import Message from "./Message";
import ChatInput from "./ChatInput";

const initialMessages = [
  {
    id: 1,
    message: "Hello! I'm your AI assistant. How can I help you today?",
    isUser: false,
    timestamp: "10:30 AM",
  },
  {
    id: 2,
    message: "Hi there! I'd like to know more about your services.",
    isUser: true,
    timestamp: "10:31 AM",
  },
  {
    id: 3,
    message:
      "I'd be happy to help you learn about our services! We offer a wide range of solutions including web development, mobile app development, and AI integration. What specific area interests you most?",
    isUser: false,
    timestamp: "10:31 AM",
  },
  {
    id: 4,
    message:
      "That sounds great! I'm particularly interested in AI integration. Can you tell me more about that?",
    isUser: true,
    timestamp: "10:32 AM",
  },
  {
    id: 5,
    message:
      "Our AI integration services include chatbot development, natural language processing, machine learning model implementation, and custom AI solutions tailored to your business needs. We work with various AI technologies and can help you automate processes, improve customer experience, and gain valuable insights from your data.",
    isUser: false,
    timestamp: "10:33 AM",
  },
];

export default function ChatBot({
  title = "AI Assistant",
  height = "600px",
  className = "",
  onSendMessage: externalOnSendMessage,
}) {
  const [messages, setMessages] = useState(initialMessages);
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);
  const messagesContainerRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  // Toggle dark mode
  const toggleDarkMode = () => {
    setIsDarkMode(!isDarkMode);
  };

  // Handle sending messages
  const handleSendMessage = async (messageText) => {
    const newUserMessage = {
      id: Date.now(),
      message: messageText,
      isUser: true,
      timestamp: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
    };

    setMessages((prev) => [...prev, newUserMessage]);

    // Call external handler if provided
    if (externalOnSendMessage) {
      externalOnSendMessage(messageText);
    }

    // Simulate bot typing
    setIsTyping(true);

    // Simulate bot response after delay
    setTimeout(() => {
      const botResponses = [
        "That's a great question! Let me help you with that.",
        "I understand what you're looking for. Here's what I can tell you...",
        "Thanks for asking! Based on your message, I'd recommend...",
        "Interesting point! Let me provide you with some insights on that.",
        "I'm here to help! Here's what you need to know about that topic.",
      ];

      const randomResponse =
        botResponses[Math.floor(Math.random() * botResponses.length)];

      const botMessage = {
        id: Date.now() + 1,
        message: randomResponse,
        isUser: false,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };

      setMessages((prev) => [...prev, botMessage]);
      setIsTyping(false);
    }, 1500);
  };

  return (
    <div className={`${isDarkMode ? "dark" : ""} ${className}`}>
      <div
        className="flex flex-col bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg overflow-hidden transition-colors duration-300"
        style={{ height }}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-4 bg-gradient-to-r from-blue-500 to-blue-600 text-white">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-white/20 rounded-full flex items-center justify-center">
              <MessageCircle size={18} />
            </div>
            <div>
              <h3 className="font-semibold text-lg">{title}</h3>
              <p className="text-blue-100 text-sm">Online now</p>
            </div>
          </div>
          <button
            onClick={toggleDarkMode}
            className="p-2 hover:bg-white/10 rounded-full transition-colors duration-200"
            aria-label="Toggle dark mode"
          >
            {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
          </button>
        </div>

        {/* Messages Container */}
        <div
          ref={messagesContainerRef}
          className="flex-1 overflow-y-auto bg-gray-50 dark:bg-gray-800 transition-colors duration-300"
          style={{ scrollBehavior: "smooth" }}
        >
          <div className="min-h-full">
            {messages.map((msg) => (
              <Message
                key={msg.id}
                message={msg.message}
                isUser={msg.isUser}
                timestamp={msg.timestamp}
              />
            ))}

            {/* Typing indicator */}
            {isTyping && (
              <div className="flex items-start gap-3 p-4 animate-fade-in">
                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center">
                  <MessageCircle
                    size={16}
                    className="text-gray-600 dark:text-gray-300"
                  />
                </div>
                <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl rounded-bl-md px-4 py-2">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div
                      className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                      style={{ animationDelay: "0.1s" }}
                    ></div>
                    <div
                      className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                      style={{ animationDelay: "0.2s" }}
                    ></div>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input */}
        <ChatInput onSendMessage={handleSendMessage} disabled={isTyping} />
      </div>
    </div>
  );
}
