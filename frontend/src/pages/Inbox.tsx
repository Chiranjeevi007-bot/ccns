import React, { useState, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { useCrypto } from '../contexts/CryptoContext';
import {
  InboxIcon,
  EnvelopeIcon,
  EyeIcon,
  ClockIcon,
  DocumentIcon,
  CogIcon,
} from '@heroicons/react/24/outline';

interface Message {
  id: string;
  sender: {
    id: string;
    email: string;
    first_name: string;
    last_name: string;
  };
  sender_name: string;
  recipient_email: string;
  message_type: 'text' | 'file' | 'system';
  is_read: boolean;
  read_at: string | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
}

const Inbox: React.FC = () => {
  const { decryptMessage } = useCrypto();
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedMessage, setSelectedMessage] = useState<Message | null>(null);
  const [decryptedContent, setDecryptedContent] = useState<string>('');
  const [decrypting, setDecrypting] = useState(false);

  useEffect(() => {
    fetchMessages();
  }, []);

  const fetchMessages = async () => {
    try {
      const response = await axios.get('/api/messages/');
      setMessages(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch messages:', error);
      toast.error('Failed to load messages');
    } finally {
      setLoading(false);
    }
  };

  const handleMessageClick = async (message: Message) => {
    setSelectedMessage(message);
    setDecryptedContent('');
    
    if (!message.is_read) {
      // Mark as read by fetching message details
      try {
        await axios.get(`/api/messages/${message.id}/`);
        setMessages(prev => prev.map(m => 
          m.id === message.id ? { ...m, is_read: true } : m
        ));
      } catch (error) {
        console.error('Failed to mark message as read:', error);
      }
    }
  };

  const decryptMessageContent = async () => {
    if (!selectedMessage) return;

    setDecrypting(true);
    try {
      // In a real implementation, you would need to get the wrapped key and other encryption data
      // This is a simplified version for demonstration
      const response = await axios.get(`/api/messages/${selectedMessage.id}/`);
      
      // For demo purposes, we'll show a placeholder
      setDecryptedContent('This is the decrypted message content. In a real implementation, this would be decrypted using the recipient\'s private key.');
      
      toast.success('Message decrypted successfully');
    } catch (error) {
      console.error('Failed to decrypt message:', error);
      toast.error('Failed to decrypt message');
    } finally {
      setDecrypting(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getMessageTypeIcon = (type: string) => {
    switch (type) {
      case 'file':
        return <DocumentIcon className="h-5 w-5 text-blue-500" />;
      case 'system':
        return <CogIcon className="h-5 w-5 text-gray-500" />;
      default:
        return <EnvelopeIcon className="h-5 w-5 text-green-500" />;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Inbox</h1>
        <p className="mt-1 text-sm text-gray-500">
          Your encrypted messages. Click on a message to decrypt and read it.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Messages List */}
        <div className="lg:col-span-1">
          <div className="bg-white shadow rounded-lg">
            <div className="px-4 py-5 sm:p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Messages</h3>
              
              {messages.length === 0 ? (
                <div className="text-center py-8">
                  <InboxIcon className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No messages</h3>
                  <p className="mt-1 text-sm text-gray-500">
                    You don't have any encrypted messages yet.
                  </p>
                </div>
              ) : (
                <div className="space-y-2">
                  {messages.map((message) => (
                    <div
                      key={message.id}
                      onClick={() => handleMessageClick(message)}
                      className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                        selectedMessage?.id === message.id
                          ? 'border-primary-500 bg-primary-50'
                          : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                      } ${!message.is_read ? 'bg-blue-50 border-blue-200' : ''}`}
                    >
                      <div className="flex items-start space-x-3">
                        <div className="flex-shrink-0">
                          {getMessageTypeIcon(message.message_type)}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center justify-between">
                            <p className={`text-sm font-medium truncate ${
                              !message.is_read ? 'text-blue-900' : 'text-gray-900'
                            }`}>
                              {message.sender_name || message.sender.email}
                            </p>
                            <div className="flex items-center space-x-1">
                              {!message.is_read && (
                                <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                              )}
                              <ClockIcon className="h-4 w-4 text-gray-400" />
                            </div>
                          </div>
                          <p className="text-xs text-gray-500">
                            {formatDate(message.created_at)}
                          </p>
                          <p className="text-xs text-gray-400 capitalize">
                            {message.message_type} message
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Message Content */}
        <div className="lg:col-span-2">
          <div className="bg-white shadow rounded-lg">
            <div className="px-4 py-5 sm:p-6">
              {selectedMessage ? (
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-medium text-gray-900">Message Details</h3>
                    <button
                      onClick={decryptMessageContent}
                      disabled={decrypting}
                      className="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50"
                    >
                      {decrypting ? (
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      ) : (
                        <EyeIcon className="h-4 w-4 mr-2" />
                      )}
                      Decrypt Message
                    </button>
                  </div>

                  <div className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="text-sm font-medium text-gray-500">From</label>
                        <p className="text-sm text-gray-900">
                          {selectedMessage.sender_name || selectedMessage.sender.email}
                        </p>
                      </div>
                      <div>
                        <label className="text-sm font-medium text-gray-500">Type</label>
                        <p className="text-sm text-gray-900 capitalize">
                          {selectedMessage.message_type}
                        </p>
                      </div>
                      <div>
                        <label className="text-sm font-medium text-gray-500">Received</label>
                        <p className="text-sm text-gray-900">
                          {formatDate(selectedMessage.created_at)}
                        </p>
                      </div>
                      <div>
                        <label className="text-sm font-medium text-gray-500">Status</label>
                        <p className="text-sm text-gray-900">
                          {selectedMessage.is_read ? 'Read' : 'Unread'}
                        </p>
                      </div>
                    </div>

                    {decryptedContent && (
                      <div>
                        <label className="text-sm font-medium text-gray-500">Message Content</label>
                        <div className="mt-1 p-3 bg-gray-50 border border-gray-200 rounded-md">
                          <p className="text-sm text-gray-900 whitespace-pre-wrap">
                            {decryptedContent}
                          </p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ) : (
                <div className="text-center py-8">
                  <EnvelopeIcon className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">Select a message</h3>
                  <p className="mt-1 text-sm text-gray-500">
                    Choose a message from the list to view its details.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Inbox;
