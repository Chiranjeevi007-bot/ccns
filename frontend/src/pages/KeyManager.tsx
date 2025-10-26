import React, { useState, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { useAuth } from '../contexts/AuthContext';
import { useCrypto } from '../contexts/CryptoContext';
import {
  KeyIcon,
  PlusIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ArrowPathIcon,
} from '@heroicons/react/24/outline';

interface Contact {
  id: string;
  contact_email: string;
  public_key: string;
  public_key_version: number;
  is_active: boolean;
  is_verified: boolean;
  nickname: string | null;
  created_at: string;
  updated_at: string;
}

interface KeyVersion {
  id: string;
  public_key: string;
  version: number;
  is_active: boolean;
  created_at: string;
  revoked_at: string | null;
}

const KeyManager: React.FC = () => {
  const { user } = useAuth();
  const { generateKeys, rsaKeyPair } = useCrypto();
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [keyVersions, setKeyVersions] = useState<KeyVersion[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddContact, setShowAddContact] = useState(false);
  const [newContact, setNewContact] = useState({
    email: '',
    publicKey: '',
    nickname: '',
  });
  const [updatingKey, setUpdatingKey] = useState(false);
  const [revertingKey, setRevertingKey] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [contactsResponse, keyVersionsResponse] = await Promise.all([
        axios.get('/api/contacts/'),
        axios.get('/api/keys/versions/'),
      ]);

      setContacts(contactsResponse.data.results || contactsResponse.data);
      setKeyVersions(keyVersionsResponse.data.results || keyVersionsResponse.data);
    } catch (error) {
      console.error('Failed to fetch data:', error);
      toast.error('Failed to load key management data');
    } finally {
      setLoading(false);
    }
  };

  const handleAddContact = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      const response = await axios.post('/api/contacts/', {
        contact_email: newContact.email,
        public_key: newContact.publicKey,
        nickname: newContact.nickname || null,
      });

      setContacts(prev => [...prev, response.data]);
      setNewContact({ email: '', publicKey: '', nickname: '' });
      setShowAddContact(false);
      toast.success('Contact added successfully');
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Failed to add contact';
      toast.error(errorMessage);
    }
  };

  const handleUpdatePublicKey = async () => {
    if (!rsaKeyPair) {
      toast.error('No RSA key pair available. Please generate keys first.');
      return;
    }

    const confirmed = window.confirm(
      'Are you sure you want to update your public key? This will make messages sent with your old key fail until recipients update their contact mappings.'
    );

    if (!confirmed) return;

    setUpdatingKey(true);
    try {
      const response = await axios.post('/api/keys/update/', {
        new_public_key: rsaKeyPair.publicKey,
        confirm_update: true,
      });

      toast.success(response.data.message);
      toast.warning(response.data.warning);
      fetchData();
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Failed to update public key';
      toast.error(errorMessage);
    } finally {
      setUpdatingKey(false);
    }
  };

  const handleRevertKey = async () => {
    const confirmed = window.confirm(
      'Are you sure you want to revert to the previous public key version?'
    );

    if (!confirmed) return;

    setRevertingKey(true);
    try {
      const response = await axios.post('/api/keys/revert/', {
        confirm_revert: true,
      });

      toast.success(response.data.message);
      fetchData();
    } catch (error: any) {
      const errorMessage = error.response?.data?.error || 'Failed to revert public key';
      toast.error(errorMessage);
    } finally {
      setRevertingKey(false);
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
        <h1 className="text-2xl font-bold text-gray-900">Key Manager</h1>
        <p className="mt-1 text-sm text-gray-500">
          Manage your cryptographic keys and contacts for secure communication.
        </p>
      </div>

      {/* Current Key Status */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-medium text-gray-900">Current Public Key</h3>
              <div className="mt-2 flex items-center space-x-4">
                <div className="flex items-center">
                  <CheckCircleIcon className="h-5 w-5 text-green-500 mr-2" />
                  <span className="text-sm text-gray-600">
                    Version {user?.public_key_version} - Active
                  </span>
                </div>
                <div className="flex items-center">
                  <KeyIcon className="h-5 w-5 text-blue-500 mr-2" />
                  <span className="text-sm text-gray-600">
                    RSA-2048 with OAEP padding
                  </span>
                </div>
              </div>
            </div>
            <div className="flex space-x-3">
              <button
                onClick={generateKeys}
                className="inline-flex items-center px-3 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
              >
                <PlusIcon className="h-4 w-4 mr-2" />
                Generate New Keys
              </button>
              <button
                onClick={handleUpdatePublicKey}
                disabled={updatingKey || !rsaKeyPair}
                className="inline-flex items-center px-3 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50"
              >
                {updatingKey ? (
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                ) : (
                  <ArrowPathIcon className="h-4 w-4 mr-2" />
                )}
                Update Public Key
              </button>
              {keyVersions.length > 1 && (
                <button
                  onClick={handleRevertKey}
                  disabled={revertingKey}
                  className="inline-flex items-center px-3 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50"
                >
                  {revertingKey ? (
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-gray-500 mr-2"></div>
                  ) : (
                    <ArrowPathIcon className="h-4 w-4 mr-2" />
                  )}
                  Revert Key
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Key Update Warning */}
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <div className="flex">
          <div className="flex-shrink-0">
            <ExclamationTriangleIcon className="h-5 w-5 text-yellow-400" />
          </div>
          <div className="ml-3">
            <h3 className="text-sm font-medium text-yellow-800">Key Update Warning</h3>
            <div className="mt-2 text-sm text-yellow-700">
              <p>
                When you update your public key, any messages or files sent using the old key will fail 
                with "Failed to send message due to key mismatch" until recipients update their contact 
                key mappings. You can revert to the previous key if needed.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Contacts */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900">Contacts</h3>
            <button
              onClick={() => setShowAddContact(true)}
              className="inline-flex items-center px-3 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              <PlusIcon className="h-4 w-4 mr-2" />
              Add Contact
            </button>
          </div>

          {contacts.length === 0 ? (
            <div className="text-center py-8">
              <KeyIcon className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">No contacts</h3>
              <p className="mt-1 text-sm text-gray-500">
                Add contacts to start sharing encrypted files and messages.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {contacts.map((contact) => (
                <div key={contact.id} className="flex items-center justify-between p-3 border border-gray-200 rounded-lg">
                  <div className="flex items-center space-x-3">
                    <div className="flex-shrink-0">
                      <div className="h-8 w-8 rounded-full bg-primary-500 flex items-center justify-center">
                        <span className="text-sm font-medium text-white">
                          {contact.contact_email.charAt(0).toUpperCase()}
                        </span>
                      </div>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        {contact.nickname || contact.contact_email}
                      </p>
                      <p className="text-xs text-gray-500">
                        Key Version {contact.public_key_version} • 
                        {contact.is_verified ? ' Verified' : ' Unverified'}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {contact.is_active ? (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        Active
                      </span>
                    ) : (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                        Inactive
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Key Versions */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Key Version History</h3>
          
          {keyVersions.length === 0 ? (
            <div className="text-center py-8">
              <KeyIcon className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">No key versions</h3>
              <p className="mt-1 text-sm text-gray-500">
                Your key version history will appear here.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {keyVersions.map((version) => (
                <div key={version.id} className="flex items-center justify-between p-3 border border-gray-200 rounded-lg">
                  <div className="flex items-center space-x-3">
                    <KeyIcon className="h-5 w-5 text-gray-400" />
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        Version {version.version}
                      </p>
                      <p className="text-xs text-gray-500">
                        Created {formatDate(version.created_at)}
                        {version.revoked_at && ` • Revoked ${formatDate(version.revoked_at)}`}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {version.is_active ? (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        Active
                      </span>
                    ) : (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                        Inactive
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Add Contact Modal */}
      {showAddContact && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Add New Contact</h3>
              <form onSubmit={handleAddContact}>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Email</label>
                    <input
                      type="email"
                      required
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      value={newContact.email}
                      onChange={(e) => setNewContact({ ...newContact, email: e.target.value })}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Public Key</label>
                    <textarea
                      required
                      rows={4}
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      value={newContact.publicKey}
                      onChange={(e) => setNewContact({ ...newContact, publicKey: e.target.value })}
                      placeholder="Paste the contact's public key here..."
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Nickname (Optional)</label>
                    <input
                      type="text"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      value={newContact.nickname}
                      onChange={(e) => setNewContact({ ...newContact, nickname: e.target.value })}
                    />
                  </div>
                </div>
                <div className="mt-6 flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={() => setShowAddContact(false)}
                    className="px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                  >
                    Add Contact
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

export default KeyManager;
