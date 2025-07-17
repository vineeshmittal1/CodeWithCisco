import { useState } from "react";
import ChatBot from "../components/Chatbot";
import { Ticket, CheckCircle, AlertCircle } from "lucide-react";

const TicketGeneration = () => {
  const [createdTickets, setCreatedTickets] = useState([]);
  const [showSuccessMessage, setShowSuccessMessage] = useState(false);

  const handleTicketCreated = (ticket) => {
    setCreatedTickets((prev) => [ticket, ...prev]);
    setShowSuccessMessage(true);
    setTimeout(() => setShowSuccessMessage(false), 5000);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-3">
              <Ticket className="h-8 w-8 text-blue-600" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  Ticket Generation
                </h1>
                <p className="text-gray-600">
                  Create support tickets with AI assistance
                </p>
              </div>
            </div>
            {createdTickets.length > 0 && (
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <CheckCircle className="h-4 w-4 text-green-500" />
                <span>
                  {createdTickets.length} ticket
                  {createdTickets.length !== 1 ? "s" : ""} created
                </span>
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Success Message */}
        {showSuccessMessage && (
          <div className="mb-6 bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-center">
              <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
              <p className="text-green-800 font-medium">
                Ticket created successfully!
              </p>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Chat Interface */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-sm border">
              <ChatBot
                title="AI Ticket Assistant"
                height="600px"
                onTicketCreated={handleTicketCreated}
              />
            </div>
          </div>

          {/* Sidebar - Recently Created Tickets */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                Recently Created Tickets
              </h3>

              {createdTickets.length === 0 ? (
                <div className="text-center py-8">
                  <AlertCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-500">No tickets created yet</p>
                  <p className="text-sm text-gray-400 mt-1">
                    Use the chat to create your first ticket
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  {createdTickets.map((ticket) => (
                    <div
                      key={ticket.id}
                      className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition-colors"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-gray-900">
                          #{ticket.id.substring(0, 8)}
                        </span>
                        <span
                          className={`px-2 py-1 rounded-full text-xs font-medium ${
                            ticket.status === "open"
                              ? "bg-green-100 text-green-800"
                              : "bg-yellow-100 text-yellow-800"
                          }`}
                        >
                          {ticket.status}
                        </span>
                      </div>

                      <div className="space-y-2 text-sm">
                        <div>
                          <span className="font-medium text-gray-600">
                            Product:
                          </span>
                          <span className="ml-2 text-gray-900">
                            {ticket.product_type}
                          </span>
                        </div>
                        <div>
                          <span className="font-medium text-gray-600">
                            Country:
                          </span>
                          <span className="ml-2 text-gray-900">
                            {ticket.customer_country}
                          </span>
                        </div>
                        <div>
                          <span className="font-medium text-gray-600">
                            Problem:
                          </span>
                          <p className="mt-1 text-gray-900 text-xs bg-gray-50 p-2 rounded">
                            {ticket.problem}
                          </p>
                        </div>
                        <div className="text-xs text-gray-500 mt-3">
                          Created: {formatDate(ticket.created_at)}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Help Section */}
            <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-6">
              <h4 className="text-sm font-semibold text-blue-900 mb-3">
                How to use:
              </h4>
              <ul className="text-sm text-blue-800 space-y-2">
                <li>• Describe your issue in detail</li>
                <li>• Include product type (Fridge, Microwave, etc.)</li>
                <li>• Mention your country</li>
                <li>• Review the generated ticket</li>
                <li>• Make edits if needed</li>
                <li>• Confirm to create the ticket</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TicketGeneration;
