import { Bot, User } from "lucide-react";

export default function Message({ message, isUser, timestamp }) {
  return (
    <div
      className={`flex items-start gap-3 p-4 animate-fade-in ${
        isUser ? "flex-row-reverse" : "flex-row"
      }`}
    >
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isUser
            ? "bg-blue-500 text-white"
            : "bg-gray-200 dark:bg-gray-700 text-gray-600 dark:text-gray-300"
        }`}
      >
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>

      {/* Message Content */}
      <div
        className={`max-w-[70%] sm:max-w-[60%] ${
          isUser ? "text-right" : "text-left"
        }`}
      >
        <div
          className={`inline-block px-4 py-2 rounded-2xl shadow-sm ${
            isUser
              ? "bg-blue-500 text-white rounded-br-md"
              : "bg-white dark:bg-gray-800 text-gray-800 dark:text-gray-200 border border-gray-200 dark:border-gray-700 rounded-bl-md"
          }`}
        >
          <p className="text-sm leading-relaxed whitespace-pre-wrap">
            {message}
          </p>
        </div>
        {timestamp && (
          <p
            className={`text-xs text-gray-500 dark:text-gray-400 mt-1 ${
              isUser ? "text-right" : "text-left"
            }`}
          >
            {timestamp}
          </p>
        )}
      </div>
    </div>
  );
}
