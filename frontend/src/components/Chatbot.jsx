import { useState, useRef, useEffect } from "react";
import {
  Moon,
  Sun,
  MessageCircle,
  Check,
  Edit,
  AlertCircle,
} from "lucide-react";
import Message from "./Message";
import ChatInput from "./ChatInput";

const initialMessages = [
  {
    id: 1,
    message:
      "Hello! I'm your AI assistant for creating support tickets. Please describe your issue including:\n\n• What product you're having trouble with (Fridge, Microwave, Washing-Machine, or Oven)\n• What country you're in\n• A detailed description of the problem\n\nI'll help you create a properly formatted ticket!",
    isUser: false,
    timestamp: "10:30 AM",
  },
];

export default function ChatBot({
  title = "Ticket Generation Assistant",
  height = "600px",
  className = "",
  onSendMessage: externalOnSendMessage,
  onTicketCreated,
}) {
  const [messages, setMessages] = useState(initialMessages);
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [currentTicketData, setCurrentTicketData] = useState({});
  const [isTicketComplete, setIsTicketComplete] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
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

    // Show typing indicator
    setIsTyping(true);

    try {
      const response = await fetch("/api/chat-ticket/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: messageText,
          session_id: sessionId,
        }),
      });

      const data = await response.json();

      if (response.ok) {
        setSessionId(data.session_id);
        setCurrentTicketData(data.ticket_data);
        setIsTicketComplete(data.is_complete);
        setSuggestions(data.suggestions || []);

        const botMessage = {
          id: Date.now() + 1,
          message: data.response_message,
          isUser: false,
          timestamp: new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          }),
        };

        setMessages((prev) => [...prev, botMessage]);
      } else {
        throw new Error(data.detail || "Failed to send message");
      }
    } catch (error) {
      console.error("Error sending message:", error);

      const errorMessage = {
        id: Date.now() + 1,
        message: "Sorry, I encountered an error. Please try again.",
        isUser: false,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };

      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const createTicket = async () => {
    if (!sessionId) return;

    setIsTyping(true);

    try {
      const response = await fetch("/api/chat-ticket/create-ticket", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          session_id: sessionId,
          confirm_creation: true,
        }),
      });

      const data = await response.json();

      if (response.ok) {
        const successMessage = {
          id: Date.now(),
          message: `✅ ${data.message}`,
          isUser: false,
          timestamp: new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          }),
        };

        setMessages((prev) => [...prev, successMessage]);
        setIsTicketComplete(false);
        setCurrentTicketData({});
        setSuggestions([]);
        setSessionId(null);

        // Call callback if provided
        if (onTicketCreated) {
          onTicketCreated(data.ticket);
        }
      } else {
        throw new Error(data.detail || "Failed to create ticket");
      }
    } catch (error) {
      console.error("Error creating ticket:", error);

      const errorMessage = {
        id: Date.now(),
        message: `❌ Failed to create ticket: ${error.message}`,
        isUser: false,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };

      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    handleSendMessage(suggestion);
  };

  // Component to display current ticket data
  const TicketPreview = ({ ticketData }) => (
    <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-700 rounded-lg p-4 my-2 mx-4">
      <h4 className="font-semibold text-blue-800 dark:text-blue-200 mb-2 flex items-center gap-2">
        <AlertCircle size={16} />
        Current Ticket Information:
      </h4>
      <div className="space-y-2 text-sm">
        <div className="flex justify-between">
          <span className="font-medium text-blue-700 dark:text-blue-300">
            Product Type:
          </span>
          <span className="text-blue-900 dark:text-blue-100">
            {ticketData.product_type || "Not specified"}
          </span>
        </div>
        <div className="flex justify-between">
          <span className="font-medium text-blue-700 dark:text-blue-300">
            Customer Country:
          </span>
          <span className="text-blue-900 dark:text-blue-100">
            {ticketData.customer_country || "Not specified"}
          </span>
        </div>
        <div className="flex flex-col gap-1">
          <span className="font-medium text-blue-700 dark:text-blue-300">
            Problem:
          </span>
          <span className="text-blue-900 dark:text-blue-100 text-xs bg-white dark:bg-gray-800 p-2 rounded border">
            {ticketData.problem || "Not specified"}
          </span>
        </div>
      </div>
    </div>
  );

  // Component to display suggestions
  const SuggestionsPanel = ({ suggestions }) => (
    <div className="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-700 rounded-lg p-4 my-2 mx-4">
      <h4 className="font-medium text-yellow-800 dark:text-yellow-200 mb-2">
        💡 Suggestions:
      </h4>
      <div className="space-y-2">
        {suggestions.map((suggestion, index) => (
          <button
            key={index}
            onClick={() => handleSuggestionClick(suggestion)}
            className="block w-full text-left text-sm text-yellow-700 dark:text-yellow-300 hover:text-yellow-900 dark:hover:text-yellow-100 bg-white dark:bg-gray-800 hover:bg-yellow-50 dark:hover:bg-yellow-900/30 border border-yellow-200 dark:border-yellow-600 rounded px-3 py-2 transition-colors"
          >
            {suggestion}
          </button>
        ))}
      </div>
    </div>
  );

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

            {/* Show current ticket data if available */}
            {Object.keys(currentTicketData).length > 0 && (
              <TicketPreview ticketData={currentTicketData} />
            )}

            {/* Show suggestions */}
            {suggestions.length > 0 && (
              <SuggestionsPanel suggestions={suggestions} />
            )}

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

        {/* Action buttons for ticket creation */}
        {isTicketComplete && (
          <div className="bg-white dark:bg-gray-900 border-t border-gray-200 dark:border-gray-700 px-4 py-3">
            <div className="flex justify-center space-x-3">
              <button
                onClick={createTicket}
                disabled={isTyping}
                className="flex items-center space-x-2 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white px-4 py-2 rounded-lg transition-colors text-sm font-medium"
              >
                <Check size={16} />
                <span>Create Ticket</span>
              </button>
              <button
                onClick={() =>
                  handleSendMessage(
                    "I want to make some changes to this ticket"
                  )
                }
                disabled={isTyping}
                className="flex items-center space-x-2 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white px-4 py-2 rounded-lg transition-colors text-sm font-medium"
              >
                <Edit size={16} />
                <span>Edit Ticket</span>
              </button>
            </div>
          </div>
        )}

        {/* Input */}
        <ChatInput
          onSendMessage={handleSendMessage}
          disabled={isTyping}
          placeholder="Describe your issue (product type, country, problem details)..."
        />
      </div>
    </div>
  );
}
