import Chatbot from "../components/Chatbot";

function Chat() {
  const handleSendMessage = (message) => {
    console.log("Message sent:", message);
  };

  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 flex items-center justify-center">
      <div className="w-full max-w-3xl mx-auto">
        
        <Chatbot
          title="Virtual Assistant"
          height="700px"
          onSendMessage={handleSendMessage}
        />
      </div>
    </div>
  );
}

export default Chat;
