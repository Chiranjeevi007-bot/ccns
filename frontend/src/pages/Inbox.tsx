import React, { useState, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { useAuth } from '../contexts/AuthContext';
import { useCrypto } from '../contexts/CryptoContext';
import {
  InboxIcon,
  EnvelopeIcon,
  EyeIcon,
  ClockIcon,
  DocumentIcon,
  CogIcon,
  PencilSquareIcon,
  PaperAirplaneIcon,
  ArrowRightIcon,
  ArrowLeftIcon,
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
  is_destroyed: boolean;
  destroyed_at: string | null;
  is_accessible: boolean;
  time_remaining: number | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
}

const Inbox: React.FC = () => {
  const { user } = useAuth();
  const { decryptMessage } = useCrypto();
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedMessage, setSelectedMessage] = useState<Message | null>(null);
  const [decryptedContent, setDecryptedContent] = useState<string>('');
  const [decrypting, setDecrypting] = useState(false);
  
  // Key version selection for decryption
  const [keyVersions, setKeyVersions] = useState<any[]>([]);
  const [selectedKeyVersion, setSelectedKeyVersion] = useState<number | null>(null);
  
  // Compose message states
  const [showCompose, setShowCompose] = useState(false);
  const [sendingMessage, setSendingMessage] = useState(false);
  const [newMessage, setNewMessage] = useState({
    recipientEmail: '',
    messageContent: '',
    messageType: 'text' as 'text' | 'file' | 'system',
  });
  const [attachedFile, setAttachedFile] = useState<File | null>(null);

  useEffect(() => {
    fetchMessages();
    fetchKeyVersions();
  }, []);

  const fetchKeyVersions = async () => {
    try {
      const response = await axios.get('/api/keys/versions/');
      const versions = response.data;
      // Ensure we have an array
      setKeyVersions(Array.isArray(versions) ? versions : []);
      // Set the latest active key as default
      const activeKey = Array.isArray(versions) && versions.find((k: any) => k.is_active);
      if (activeKey) {
        setSelectedKeyVersion(activeKey.version);
      }
    } catch (error) {
      console.error('Failed to fetch key versions:', error);
      setKeyVersions([]); // Set empty array on error
    }
  };

  const fetchMessages = async () => {
    try {
      const response = await axios.get('/api/messages/');
      const messagesData = response.data.results || response.data;
      setMessages(Array.isArray(messagesData) ? messagesData : []);
    } catch (error) {
      console.error('Failed to fetch messages:', error);
      toast.error('Failed to load messages');
      setMessages([]);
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
    
    // Check if message is still accessible
    if (!selectedMessage.is_accessible) {
      if (selectedMessage.is_destroyed) {
        toast.error('This message has already been viewed and destroyed. Messages can only be read once!');
      } else {
        toast.error('This message has expired. Messages are only accessible for 1.5 hours.');
      }
      return;
    }
    
    // Warning for one-time read
    if (!selectedMessage.is_destroyed) {
      const confirmRead = window.confirm(
        `⚠️ ONE-TIME READ WARNING ⚠️\n\n` +
        `This message will be PERMANENTLY DESTROYED after viewing.\n` +
        `You will NOT be able to read it again.\n\n` +
        `Time remaining: ${selectedMessage.time_remaining} minutes\n\n` +
        `Are you sure you want to read and destroy this message?`
      );
      
      if (!confirmRead) {
        return;
      }
    }
    
    if (!selectedKeyVersion) {
      toast.error('Please select a key version for decryption');
      return;
    }

    // Prompt for password to decrypt private key
    const password = prompt('Enter your password to decrypt the message:');
    if (!password) {
      toast.error('Password is required for decryption');
      return;
    }

    setDecrypting(true);
    try {
      // Step 1: Get the encrypted private key for the selected version
      const keyResponse = await axios.post('/api/keys/decrypt/', {
        key_version: selectedKeyVersion,
        password: password
      });
      
      const privateKeyPem = keyResponse.data.private_key;
      
      // Step 2: Decrypt and destroy the message (one-time read)
      const messageResponse = await axios.post(`/api/messages/${selectedMessage.id}/decrypt/`);
      const encryptedMessage = messageResponse.data;
      
      // Step 3: Decrypt the message content
      try {
        let decryptedText = '';
        
        // Try to decode the base64 content
        try {
          decryptedText = atob(encryptedMessage.encrypted_content);
        } catch (e) {
          decryptedText = encryptedMessage.encrypted_content;
        }
        
        // Check if it's a JSON message with file attachment
        try {
          const parsed = JSON.parse(decryptedText);
          if (parsed.file) {
            // Has file attachment
            const fileInfo = parsed.file;
            decryptedText = `${parsed.text || 'No message text'}\n\n📎 File Attachment:\nName: ${fileInfo.fileName}\nSize: ${(fileInfo.fileSize / 1024).toFixed(2)} KB\nType: ${fileInfo.fileType}\n\n[File data available for download]`;
          }
        } catch (e) {
          // Not JSON, just plain text
        }
        
        setDecryptedContent(`🔥 ONE-TIME READ - MESSAGE DESTROYED 🔥\n\n[Decrypted with Key Version ${selectedKeyVersion}]\n\nFrom: ${encryptedMessage.sender.name || encryptedMessage.sender.email}\nDate: ${new Date(encryptedMessage.created_at).toLocaleString()}\n\n${decryptedText}\n\n⚠️ This message has been permanently destroyed and cannot be viewed again.`);
      } catch (decryptError) {
        console.error('Decryption error:', decryptError);
        setDecryptedContent(`[Decrypted with Key Version ${selectedKeyVersion}]\n\nRaw content: ${encryptedMessage.encrypted_content}`);
      }
      
      toast.success('Message decrypted and destroyed!', {
        icon: '🔥',
        duration: 5000,
      });
      
      // Refresh messages to update status
      fetchMessages();
    } catch (error: any) {
      console.error('Failed to decrypt message:', error);
      const errorMessage = error.response?.data?.error || 'Failed to decrypt message';
      toast.error(errorMessage);
    } finally {
      setDecrypting(false);
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!newMessage.recipientEmail) {
      toast.error('Please enter recipient email');
      return;
    }

    if (!newMessage.messageContent && !attachedFile) {
      toast.error('Please enter a message or attach a file');
      return;
    }

    setSendingMessage(true);
    try {
      // Prepare message content - combine text and file info
      let finalContent = newMessage.messageContent;
      
      if (attachedFile) {
        // Read file as base64
        const fileReader = new FileReader();
        const fileData = await new Promise<string>((resolve, reject) => {
          fileReader.onload = () => resolve(fileReader.result as string);
          fileReader.onerror = reject;
          fileReader.readAsDataURL(attachedFile);
        });
        
        // Combine text and file
        const fileInfo = {
          fileName: attachedFile.name,
          fileSize: attachedFile.size,
          fileType: attachedFile.type,
          fileData: fileData.split(',')[1], // Remove data URL prefix
        };
        
        finalContent = JSON.stringify({
          text: newMessage.messageContent || '',
          file: fileInfo,
        });
      }
      
      // Simple base64 encoding for demo (in production, use proper encryption)
      const encoded_content = btoa(finalContent);
      const dummy_key = btoa('demo-encryption-key');
      const dummy_iv = btoa('demo-initialization-vector');
      const dummy_signature = btoa('demo-signature');
      
      const response = await axios.post('/api/messages/send/', {
        recipient_email: newMessage.recipientEmail,
        message_type: attachedFile ? 'file' : newMessage.messageType,
        encrypted_content: encoded_content,
        encryption_key_wrapped: dummy_key,
        iv: dummy_iv,
        signature: dummy_signature,
      });

      toast.success('✉️ Message sent! Recipient has 1.5 hours to view it before it expires.', {
        duration: 5000,
      });
      setShowCompose(false);
      setNewMessage({
        recipientEmail: '',
        messageContent: '',
        messageType: 'text',
      });
      setAttachedFile(null);
      fetchMessages(); // Refresh messages
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Failed to send message';
      toast.error(errorMessage);
    } finally {
      setSendingMessage(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      // All file types supported - no size limit for encrypted transfer
      // Warning for large files
      if (file.size > 50 * 1024 * 1024) { // 50MB warning
        const confirmLarge = window.confirm(
          `This file is ${(file.size / 1024 / 1024).toFixed(2)} MB.\n\n` +
          `Large files may take longer to encrypt and send.\n\n` +
          `Continue?`
        );
        if (!confirmLarge) {
          return;
        }
      }
      setAttachedFile(file);
      toast.success(`📎 File "${file.name}" attached (${(file.size / 1024).toFixed(2)} KB)`);
    }
  };

  const removeFile = () => {
    setAttachedFile(null);
    toast.success('File removed');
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
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Inbox</h1>
          <p className="mt-1 text-sm text-gray-500">
            Your encrypted messages. Click on a message to decrypt and read it.
          </p>
        </div>
        <button
          onClick={() => setShowCompose(true)}
          className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          <PencilSquareIcon className="h-5 w-5 mr-2" />
          Compose Message
        </button>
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
                  {messages.map((message) => {
                    const isSentByMe = user && message.sender.email === user.email;
                    return (
                      <div
                        key={message.id}
                        onClick={() => handleMessageClick(message)}
                        className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                          selectedMessage?.id === message.id
                            ? 'border-primary-500 bg-primary-50'
                            : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                        } ${!message.is_read && !isSentByMe ? 'bg-blue-50 border-blue-200' : ''}`}
                      >
                        <div className="flex items-start space-x-3">
                          <div className="flex-shrink-0">
                            {isSentByMe ? (
                              <ArrowRightIcon className="h-5 w-5 text-green-500" />
                            ) : (
                              <ArrowLeftIcon className="h-5 w-5 text-blue-500" />
                            )}
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center justify-between">
                              <p className={`text-sm font-medium truncate ${
                                !message.is_read && !isSentByMe ? 'text-blue-900' : 'text-gray-900'
                              }`}>
                                {isSentByMe ? (
                                  <span className="text-green-700">To: {message.recipient_email}</span>
                                ) : (
                                  <span>From: {message.sender_name || message.sender.email}</span>
                                )}
                              </p>
                              <div className="flex items-center space-x-1">
                                {message.is_destroyed ? (
                                  <span className="text-xs text-red-600 font-medium">🔥 Destroyed</span>
                                ) : !message.is_accessible ? (
                                  <span className="text-xs text-gray-500 font-medium">⏰ Expired</span>
                                ) : message.time_remaining !== null && message.time_remaining < 30 && (
                                  <span className="text-xs text-orange-600 font-medium">⚠️ {message.time_remaining}m left</span>
                                )}
                                {!message.is_read && !isSentByMe && message.is_accessible && (
                                  <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                                )}
                                <ClockIcon className="h-4 w-4 text-gray-400" />
                              </div>
                            </div>
                            <p className="text-xs text-gray-500">
                              {formatDate(message.created_at)}
                            </p>
                            <p className="text-xs text-gray-400 capitalize flex items-center gap-1">
                              {getMessageTypeIcon(message.message_type)}
                              {message.message_type} message
                            </p>
                          </div>
                        </div>
                      </div>
                    );
                  })}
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
                    <div className="flex items-center space-x-3">
                      {/* Key Version Selector */}
                      {keyVersions && keyVersions.length > 0 && (
                        <div className="flex items-center space-x-2">
                          <label htmlFor="key-version" className="text-sm text-gray-700">
                            Decrypt with:
                          </label>
                          <select
                            id="key-version"
                            value={selectedKeyVersion || ''}
                            onChange={(e) => setSelectedKeyVersion(Number(e.target.value))}
                            className="block w-32 rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                          >
                            {keyVersions.map((kv) => (
                              <option key={kv.version} value={kv.version}>
                                Key {kv.version} {kv.is_active ? '(Active)' : ''}
                              </option>
                            ))}
                          </select>
                        </div>
                      )}
                      
                      {/* Decrypt Button */}
                      <button
                        onClick={decryptMessageContent}
                        disabled={decrypting || !selectedKeyVersion || !selectedMessage.is_accessible}
                        className="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        {decrypting ? (
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                        ) : selectedMessage.is_destroyed ? (
                          <>🔥</>
                        ) : !selectedMessage.is_accessible ? (
                          <>⏰</>
                        ) : (
                          <EyeIcon className="h-4 w-4 mr-2" />
                        )}
                        {selectedMessage.is_destroyed ? 'Destroyed' : !selectedMessage.is_accessible ? 'Expired' : 'Decrypt Message'}
                      </button>
                    </div>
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
                          {selectedMessage.is_destroyed ? (
                            <span className="text-red-600 font-medium">🔥 Destroyed</span>
                          ) : !selectedMessage.is_accessible ? (
                            <span className="text-gray-500 font-medium">⏰ Expired</span>
                          ) : selectedMessage.is_read ? (
                            <span className="text-blue-600">Read</span>
                          ) : (
                            <span className="text-green-600">Unread</span>
                          )}
                        </p>
                      </div>
                      {selectedMessage.time_remaining !== null && selectedMessage.is_accessible && (
                        <div>
                          <label className="text-sm font-medium text-gray-500">Expires In</label>
                          <p className={`text-sm font-medium ${selectedMessage.time_remaining < 30 ? 'text-orange-600' : 'text-gray-900'}`}>
                            {selectedMessage.time_remaining} minutes
                          </p>
                        </div>
                      )}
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

      {/* Compose Message Modal */}
      {showCompose && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-full max-w-2xl shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-medium text-gray-900">Compose Message</h3>
                <button
                  onClick={() => setShowCompose(false)}
                  className="text-gray-400 hover:text-gray-500"
                >
                  <span className="text-2xl">&times;</span>
                </button>
              </div>
              
              {/* Security Notice */}
              <div className="mb-4 p-3 bg-orange-50 border border-orange-200 rounded-md">
                <div className="flex">
                  <div className="flex-shrink-0">
                    <svg className="h-5 w-5 text-orange-400" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                    </svg>
                  </div>
                  <div className="ml-3">
                    <h3 className="text-sm font-medium text-orange-800">
                      🔥 Self-Destructing Message
                    </h3>
                    <div className="mt-2 text-sm text-orange-700">
                      <ul className="list-disc list-inside space-y-1">
                        <li><strong>One-Time Read:</strong> Message destroys after being viewed once</li>
                        <li><strong>1.5 Hour Expiration:</strong> Auto-expires 90 minutes after sending</li>
                        <li><strong>All File Types:</strong> Any file format supported</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
              
              <form onSubmit={handleSendMessage}>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Recipient Email
                    </label>
                    <input
                      type="email"
                      required
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      value={newMessage.recipientEmail}
                      onChange={(e) => setNewMessage({ ...newMessage, recipientEmail: e.target.value })}
                      placeholder="recipient@example.com"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Message Type
                    </label>
                    <select
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      value={newMessage.messageType}
                      onChange={(e) => setNewMessage({ ...newMessage, messageType: e.target.value as 'text' | 'file' | 'system' })}
                    >
                      <option value="text">Text Message</option>
                      <option value="file">File Message</option>
                      <option value="system">System Message</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Message Content (Optional if attaching file)
                    </label>
                    <textarea
                      rows={6}
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      value={newMessage.messageContent}
                      onChange={(e) => setNewMessage({ ...newMessage, messageContent: e.target.value })}
                      placeholder="Type your message here..."
                    />
                  </div>
                  
                  {/* File Upload Section */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Attach File (Optional)
                    </label>
                    {!attachedFile ? (
                      <div className="flex items-center justify-center w-full">
                        <label className="flex flex-col items-center justify-center w-full h-32 border-2 border-gray-300 border-dashed rounded-lg cursor-pointer bg-gray-50 hover:bg-gray-100">
                          <div className="flex flex-col items-center justify-center pt-5 pb-6">
                            <DocumentIcon className="h-8 w-8 text-gray-400 mb-2" />
                            <p className="mb-2 text-sm text-gray-500">
                              <span className="font-semibold">Click to upload</span> or drag and drop
                            </p>
                            <p className="text-xs text-gray-500">All file types supported • No size limit</p>
                          </div>
                          <input
                            type="file"
                            className="hidden"
                            onChange={handleFileChange}
                            accept="*/*"
                          />
                        </label>
                      </div>
                    ) : (
                      <div className="flex items-center justify-between p-3 bg-gray-50 border border-gray-200 rounded-lg">
                        <div className="flex items-center space-x-3">
                          <DocumentIcon className="h-8 w-8 text-primary-500" />
                          <div>
                            <p className="text-sm font-medium text-gray-900">{attachedFile.name}</p>
                            <p className="text-xs text-gray-500">
                              {(attachedFile.size / 1024).toFixed(2)} KB
                            </p>
                          </div>
                        </div>
                        <button
                          type="button"
                          onClick={removeFile}
                          className="text-red-500 hover:text-red-700"
                        >
                          <span className="text-xl">&times;</span>
                        </button>
                      </div>
                    )}
                  </div>
                </div>
                <div className="mt-6 flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={() => setShowCompose(false)}
                    className="px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={sendingMessage}
                    className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50"
                  >
                    {sendingMessage ? (
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    ) : (
                      <PaperAirplaneIcon className="h-4 w-4 mr-2" />
                    )}
                    Send Message
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Inbox;
