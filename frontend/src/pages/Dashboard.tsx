import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import toast from 'react-hot-toast';
import {
  CloudArrowUpIcon,
  InboxIcon,
  KeyIcon,
  DocumentTextIcon,
  ShieldCheckIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline';

interface DashboardStats {
  totalFiles: number;
  totalMessages: number;
  totalContacts: number;
  auditLogs: number;
}

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStats>({
    totalFiles: 0,
    totalMessages: 0,
    totalContacts: 0,
    auditLogs: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Use the optimized dashboard stats endpoint
      const response = await axios.get('/api/dashboard/stats/');
      
      setStats({
        totalFiles: response.data.files || 0,
        totalMessages: response.data.messages || 0,
        totalContacts: response.data.contacts || 0,
        auditLogs: response.data.audit_logs || 0,
      });
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const statsCards = [
    {
      name: 'Encrypted Files',
      value: stats.totalFiles,
      icon: CloudArrowUpIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Messages',
      value: stats.totalMessages,
      icon: InboxIcon,
      color: 'bg-green-500',
    },
    {
      name: 'Contacts',
      value: stats.totalContacts,
      icon: KeyIcon,
      color: 'bg-purple-500',
    },
    {
      name: 'Audit Logs',
      value: stats.auditLogs,
      icon: DocumentTextIcon,
      color: 'bg-orange-500',
    },
  ];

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
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Welcome back, {user?.first_name}! Here's an overview of your secure communications.
        </p>
      </div>

      {/* Security Status */}
      <div className="bg-white overflow-hidden shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ShieldCheckIcon className="h-8 w-8 text-green-500" />
            </div>
            <div className="ml-3">
              <h3 className="text-lg font-medium text-gray-900">Security Status</h3>
              <div className="mt-1">
                <p className="text-sm text-gray-500">
                  Your cryptographic keys are active and secure
                </p>
                <div className="mt-2 flex items-center text-sm">
                  <span className="text-green-600 font-medium">
                    Key Version: {user?.public_key_version}
                  </span>
                  <span className="ml-2 text-gray-400">•</span>
                  <span className="ml-2 text-green-600 font-medium">
                    Status: Active
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {statsCards.map((card) => {
          const Icon = card.icon;
          return (
            <div key={card.name} className="bg-white overflow-hidden shadow rounded-lg">
              <div className="p-5">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <div className={`${card.color} p-3 rounded-md`}>
                      <Icon className="h-6 w-6 text-white" />
                    </div>
                  </div>
                  <div className="ml-5 w-0 flex-1">
                    <dl>
                      <dt className="text-sm font-medium text-gray-500 truncate">
                        {card.name}
                      </dt>
                      <dd className="text-lg font-medium text-gray-900">
                        {card.value}
                      </dd>
                    </dl>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Quick Actions */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <button 
              onClick={() => navigate('/upload')}
              className="inline-flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              <CloudArrowUpIcon className="h-5 w-5 mr-2" />
              Upload File
            </button>
            <button 
              onClick={() => navigate('/inbox')}
              className="inline-flex items-center justify-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              <InboxIcon className="h-5 w-5 mr-2" />
              Send Message
            </button>
            <button 
              onClick={() => navigate('/keys')}
              className="inline-flex items-center justify-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              <KeyIcon className="h-5 w-5 mr-2" />
              Manage Keys
            </button>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Recent Activity</h3>
          <div className="text-sm text-gray-500">
            <p>No recent activity to display.</p>
            <p className="mt-2">Your encrypted files and messages will appear here.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
