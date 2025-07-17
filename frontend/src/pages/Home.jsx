import React from "react";
import { Link } from "react-router-dom";
import { Ticket, MessageSquare, Home as HomeIcon } from "lucide-react";

const Home = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-3">
              <HomeIcon className="h-8 w-8 text-blue-600" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  Support Platform
                </h1>
                <p className="text-gray-600">
                  AI-powered customer support system
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Welcome to the Support Platform
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Get help with your products through our AI-powered support system.
            Create tickets, chat with agents, and track your support requests.
          </p>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          {/* Ticket Generation */}
          <Link to="/tickets" className="group">
            <div className="bg-white rounded-lg shadow-md border border-gray-200 p-8 hover:shadow-lg transition-shadow group-hover:border-blue-300">
              <div className="flex items-center justify-center w-16 h-16 bg-blue-100 rounded-lg mb-6 mx-auto group-hover:bg-blue-200 transition-colors">
                <Ticket className="h-8 w-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3 text-center">
                Create Support Ticket
              </h3>
              <p className="text-gray-600 text-center mb-4">
                Describe your issue and our AI will help you create a properly
                formatted support ticket
              </p>
              <div className="text-center">
                <span className="text-blue-600 font-medium group-hover:text-blue-700">
                  Get Started →
                </span>
              </div>
            </div>
          </Link>

          {/* Chat Support */}
          <div className="bg-white rounded-lg shadow-md border border-gray-200 p-8 opacity-75">
            <div className="flex items-center justify-center w-16 h-16 bg-gray-100 rounded-lg mb-6 mx-auto">
              <MessageSquare className="h-8 w-8 text-gray-500" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-3 text-center">
              Live Chat Support
            </h3>
            <p className="text-gray-600 text-center mb-4">
              Chat directly with our support agents for real-time assistance
            </p>
            <div className="text-center">
              <span className="text-gray-500 font-medium">Coming Soon</span>
            </div>
          </div>
        </div>

        {/* How it Works */}
        <div className="mt-16 bg-white rounded-lg shadow-sm border border-gray-200 p-8">
          <h3 className="text-2xl font-bold text-gray-900 mb-6 text-center">
            How It Works
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="flex items-center justify-center w-12 h-12 bg-blue-100 rounded-full mb-4 mx-auto">
                <span className="text-blue-600 font-bold">1</span>
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">
                Describe Your Issue
              </h4>
              <p className="text-gray-600 text-sm">
                Tell our AI about your problem including product type, location,
                and details
              </p>
            </div>
            <div className="text-center">
              <div className="flex items-center justify-center w-12 h-12 bg-blue-100 rounded-full mb-4 mx-auto">
                <span className="text-blue-600 font-bold">2</span>
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">
                Review Generated Ticket
              </h4>
              <p className="text-gray-600 text-sm">
                Our AI creates a structured ticket and you can make edits or
                provide feedback
              </p>
            </div>
            <div className="text-center">
              <div className="flex items-center justify-center w-12 h-12 bg-blue-100 rounded-full mb-4 mx-auto">
                <span className="text-blue-600 font-bold">3</span>
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">Get Support</h4>
              <p className="text-gray-600 text-sm">
                Your ticket is assigned to appropriate agents and you receive
                assistance
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;
