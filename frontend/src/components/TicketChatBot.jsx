import { useState, useRef, useEffect } from "react";
import { Send, Check, X, Edit, Loader2 } from "lucide-react";

const TicketChatBot = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      message:
        "Hello! I'm here to help you create a support ticket. Please describe your issue and I'll help you generate a proper ticket.",
      isUser: false,
      timestamp: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
    },
  ]);

  const [inputValue, setInputValue] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [currentTicketData, setCurrentTicketData] = useState({});
  const [isTicketComplete, setIsTicketComplete] = useState(false);
  const [suggestions, setSuggestions] = useState([]);

  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (messageText) => {
    if (!messageText.trim()) return;

    const userMessage = {
      id: Date.now(),
      message: messageText,
      isUser: true,
      timestamp: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue("");
    setIsLoading(true);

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
      setIsLoading(false);
    }
  };

  const createTicket = async () => {
    if (!sessionId) return;

    setIsLoading(true);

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
        setSessionId(null);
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
      setIsLoading(false);
    }
  };

  const provideFeedback = async (feedback) => {
    if (!sessionId) return;

    setIsLoading(true);

    try {
      const response = await fetch(
        `/api/chat-ticket/session/${sessionId}/feedback`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ feedback }),
        }
      );

      const data = await response.json();

      if (response.ok) {
        const feedbackMessage = {
          id: Date.now(),
          message:
            data.updated_ticket_data.response_message ||
            "I've updated the ticket based on your feedback.",
          isUser: false,
          timestamp: new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          }),
        };

        setMessages((prev) => [...prev, feedbackMessage]);
        setCurrentTicketData(data.updated_ticket_data);
      }
    } catch (error) {
      console.error("Error providing feedback:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    sendMessage(suggestion);
  };

  const TicketPreview = ({ ticketData }) => (
    <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 my-2">
      <h4 className="font-semibold text-gray-800 mb-2">
        📋 Current Ticket Information:
      </h4>
      <div className="space-y-2 text-sm">
        <div>
          <span className="font-medium text-gray-600">Product Type:</span>
          <span className="ml-2 text-gray-800">
            {ticketData.product_type || "Not specified"}
          </span>
        </div>
        <div>
          <span className="font-medium text-gray-600">Customer Country:</span>
          <span className="ml-2 text-gray-800">
            {ticketData.customer_country || "Not specified"}
          </span>
        </div>
        <div>
          <span className="font-medium text-gray-600">Problem:</span>
          <span className="ml-2 text-gray-800">
            {ticketData.problem || "Not specified"}
          </span>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <h1 className="text-xl font-semibold text-gray-800">
          Ticket Generation Chat
        </h1>
        <p className="text-sm text-gray-600 mt-1">
          Describe your issue and I'll help you create a support ticket
        </p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${
              message.isUser ? "justify-end" : "justify-start"
            }`}
          >
            <div
              className={`max-w-[70%] rounded-lg px-4 py-2 ${
                message.isUser
                  ? "bg-blue-500 text-white"
                  : "bg-white text-gray-800 border border-gray-200"
              }`}
            >
              <p className="text-sm whitespace-pre-wrap">{message.message}</p>
              <p className="text-xs mt-1 opacity-70">{message.timestamp}</p>
            </div>
          </div>
        ))}

        {/* Show current ticket data if available */}
        {Object.keys(currentTicketData).length > 0 && (
          <div className="flex justify-start">
            <div className="max-w-[70%]">
              <TicketPreview ticketData={currentTicketData} />
            </div>
          </div>
        )}

        {/* Show suggestions */}
        {suggestions.length > 0 && (
          <div className="flex justify-start">
            <div className="max-w-[70%]">
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                <h4 className="font-medium text-blue-800 mb-2">
                  💡 Suggestions:
                </h4>
                <div className="space-y-2">
                  {suggestions.map((suggestion, index) => (
                    <button
                      key={index}
                      onClick={() => handleSuggestionClick(suggestion)}
                      className="block w-full text-left text-sm text-blue-700 hover:text-blue-900 bg-white hover:bg-blue-50 border border-blue-200 rounded px-3 py-2 transition-colors"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Loading indicator */}
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-lg px-4 py-3">
              <div className="flex items-center space-x-2">
                <Loader2 className="h-4 w-4 animate-spin text-gray-500" />
                <span className="text-sm text-gray-500">Thinking...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Action buttons */}
      {isTicketComplete && (
        <div className="bg-white border-t border-gray-200 px-6 py-4">
          <div className="flex space-x-3">
            <button
              onClick={createTicket}
              disabled={isLoading}
              className="flex items-center space-x-2 bg-green-500 hover:bg-green-600 disabled:bg-gray-300 text-white px-4 py-2 rounded-lg transition-colors"
            >
              <Check className="h-4 w-4" />
              <span>Create Ticket</span>
            </button>
            <button
              onClick={() =>
                sendMessage("I want to make some changes to the ticket")
              }
              disabled={isLoading}
              className="flex items-center space-x-2 bg-yellow-500 hover:bg-yellow-600 disabled:bg-gray-300 text-white px-4 py-2 rounded-lg transition-colors"
            >
              <Edit className="h-4 w-4" />
              <span>Edit Ticket</span>
            </button>
          </div>
        </div>
      )}

      {/* Input */}
      <div className="bg-white border-t border-gray-200 px-6 py-4">
        <div className="flex space-x-3">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Describe your issue..."
            className="flex-1 border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            onKeyPress={(e) => {
              if (e.key === "Enter" && !isLoading) {
                sendMessage(inputValue);
              }
            }}
            disabled={isLoading}
          />
          <button
            onClick={() => sendMessage(inputValue)}
            disabled={isLoading || !inputValue.trim()}
            className="bg-blue-500 hover:bg-blue-600 disabled:bg-gray-300 text-white px-4 py-2 rounded-lg transition-colors flex items-center space-x-2"
          >
            <Send className="h-4 w-4" />
            <span>Send</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default TicketChatBot;
