import React, { useState, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import {
  DocumentTextIcon,
  ShieldCheckIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  CheckCircleIcon,
} from '@heroicons/react/24/outline';

interface AuditLog {
  id: string;
  user_email: string;
  action: string;
  resource_type: string | null;
  resource_id: string | null;
  details: Record<string, any>;
  ip_address: string;
  user_agent: string | null;
  previous_hash: string | null;
  current_hash: string;
  timestamp: string;
}

const AuditLog: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [verifying, setVerifying] = useState(false);
  const [verificationResult, setVerificationResult] = useState<{
    is_valid: boolean;
    message: string;
  } | null>(null);

  useEffect(() => {
    fetchAuditLogs();
  }, []);

  const fetchAuditLogs = async () => {
    try {
      const response = await axios.get('/api/audit/');
      const logsData = response.data.results || response.data;
      setLogs(Array.isArray(logsData) ? logsData : []);
    } catch (error) {
      console.error('Failed to fetch audit logs:', error);
      toast.error('Failed to load audit logs');
      setLogs([]);
    } finally {
      setLoading(false);
    }
  };

  const verifyAuditTrail = async () => {
    setVerifying(true);
    try {
      const response = await axios.get('/api/audit/verify/');
      setVerificationResult(response.data);
      
      if (response.data.is_valid) {
        toast.success('Audit trail verification successful');
      } else {
        toast.error('Audit trail verification failed');
      }
    } catch (error) {
      console.error('Failed to verify audit trail:', error);
      toast.error('Failed to verify audit trail');
    } finally {
      setVerifying(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  };

  const getActionIcon = (action: string) => {
    switch (action) {
      case 'login':
      case 'logout':
        return <ShieldCheckIcon className="h-5 w-5 text-green-500" />;
      case 'file_upload':
      case 'file_download':
      case 'file_share':
        return <DocumentTextIcon className="h-5 w-5 text-blue-500" />;
      case 'message_send':
      case 'message_read':
        return <DocumentTextIcon className="h-5 w-5 text-purple-500" />;
      case 'key_generate':
      case 'key_update':
        return <ShieldCheckIcon className="h-5 w-5 text-orange-500" />;
      case 'access_denied':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />;
      default:
        return <ClockIcon className="h-5 w-5 text-gray-500" />;
    }
  };

  const getActionColor = (action: string) => {
    switch (action) {
      case 'login':
      case 'logout':
        return 'bg-green-100 text-green-800';
      case 'file_upload':
      case 'file_download':
      case 'file_share':
        return 'bg-blue-100 text-blue-800';
      case 'message_send':
      case 'message_read':
        return 'bg-purple-100 text-purple-800';
      case 'key_generate':
      case 'key_update':
        return 'bg-orange-100 text-orange-800';
      case 'access_denied':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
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
          <h1 className="text-2xl font-bold text-gray-900">Audit Log</h1>
          <p className="mt-1 text-sm text-gray-500">
            Tamper-evident audit trail with hash chaining for all system activities.
          </p>
        </div>
        <button
          onClick={verifyAuditTrail}
          disabled={verifying}
          className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50"
        >
          {verifying ? (
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
          ) : (
            <CheckCircleIcon className="h-4 w-4 mr-2" />
          )}
          Verify Trail
        </button>
      </div>

      {/* Verification Result */}
      {verificationResult && (
        <div className={`rounded-lg p-4 ${
          verificationResult.is_valid 
            ? 'bg-green-50 border border-green-200' 
            : 'bg-red-50 border border-red-200'
        }`}>
          <div className="flex">
            <div className="flex-shrink-0">
              {verificationResult.is_valid ? (
                <CheckCircleIcon className="h-5 w-5 text-green-400" />
              ) : (
                <ExclamationTriangleIcon className="h-5 w-5 text-red-400" />
              )}
            </div>
            <div className="ml-3">
              <h3 className={`text-sm font-medium ${
                verificationResult.is_valid ? 'text-green-800' : 'text-red-800'
              }`}>
                Audit Trail Verification
              </h3>
              <div className={`mt-2 text-sm ${
                verificationResult.is_valid ? 'text-green-700' : 'text-red-700'
              }`}>
                <p>{verificationResult.message}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Security Notice */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex">
          <div className="flex-shrink-0">
            <ShieldCheckIcon className="h-5 w-5 text-blue-400" />
          </div>
          <div className="ml-3">
            <h3 className="text-sm font-medium text-blue-800">Tamper-Evident Design</h3>
            <div className="mt-2 text-sm text-blue-700">
              <p>
                This audit trail uses cryptographic hash chaining to ensure integrity. Each log entry 
                contains a hash of the previous entry, making any tampering immediately detectable.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Audit Logs */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Activity Log</h3>
          
          {logs.length === 0 ? (
            <div className="text-center py-8">
              <DocumentTextIcon className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">No audit logs</h3>
              <p className="mt-1 text-sm text-gray-500">
                Your activity logs will appear here.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {logs.map((log) => (
                <div key={log.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start space-x-3">
                    <div className="flex-shrink-0">
                      {getActionIcon(log.action)}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-2">
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getActionColor(log.action)}`}>
                            {log.action.replace('_', ' ').toUpperCase()}
                          </span>
                          {log.resource_type && (
                            <span className="text-xs text-gray-500">
                              {log.resource_type}
                            </span>
                          )}
                        </div>
                        <div className="flex items-center space-x-2">
                          <ClockIcon className="h-4 w-4 text-gray-400" />
                          <span className="text-xs text-gray-500">
                            {formatDate(log.timestamp)}
                          </span>
                        </div>
                      </div>
                      
                      <div className="mt-2 space-y-1">
                        {log.details && Object.keys(log.details).length > 0 && (
                          <div className="text-sm text-gray-600">
                            {Object.entries(log.details).map(([key, value]) => (
                              <div key={key} className="flex">
                                <span className="font-medium text-gray-500">{key}:</span>
                                <span className="ml-2">{String(value)}</span>
                              </div>
                            ))}
                          </div>
                        )}
                        
                        <div className="text-xs text-gray-400">
                          <div>IP: {log.ip_address}</div>
                          <div className="mt-1">
                            Hash: {log.current_hash.substring(0, 16)}...
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AuditLog;
