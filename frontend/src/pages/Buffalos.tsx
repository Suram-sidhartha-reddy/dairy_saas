import React, { useEffect, useState } from 'react';
import { buffalos } from '../api';
import { Buffalo, BuffaloAnalytics } from '../types';
import { Plus, Edit, Trash2, TrendingUp } from 'lucide-react';

const BuffalosPage: React.FC = () => {
  const [buffaloList, setBuffaloList] = useState<Buffalo[]>([]);
  const [selectedBuffalo, setSelectedBuffalo] = useState<Buffalo | null>(null);
  const [analytics, setAnalytics] = useState<BuffaloAnalytics | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadBuffalos();
  }, []);

  const loadBuffalos = async () => {
    try {
      const data = await buffalos.getAll();
      setBuffaloList(data);
    } catch (error) {
      console.error('Failed to load buffalos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleViewAnalytics = async (buffalo: Buffalo) => {
    try {
      const data = await buffalos.getAnalytics(buffalo.id);
      setAnalytics(data);
      setSelectedBuffalo(buffalo);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    }
  };

  const handleDelete = async (id: number) => {
    if (window.confirm('Are you sure you want to delete this buffalo?')) {
      try {
        await buffalos.delete(id);
        loadBuffalos();
      } catch (error) {
        console.error('Failed to delete buffalo:', error);
      }
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800';
      case 'dry':
        return 'bg-yellow-100 text-yellow-800';
      case 'sick':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading buffalos...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Buffalo Management</h1>
        <button onClick={() => setShowForm(true)} className="btn-primary flex items-center space-x-2">
          <Plus size={20} />
          <span>Add Buffalo</span>
        </button>
      </div>

      {/* Buffalo List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {buffaloList.map((buffalo) => (
          <div key={buffalo.id} className="card hover:shadow-lg transition-shadow">
            <div className="flex items-start justify-between mb-4">
              <div>
                <h3 className="text-xl font-bold text-gray-900">{buffalo.tag_number}</h3>
                <p className="text-sm text-gray-600">{buffalo.breed || 'Unknown breed'}</p>
              </div>
              <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(buffalo.status)}`}>
                {buffalo.status}
              </span>
            </div>

            <div className="space-y-2 text-sm text-gray-600 mb-4">
              {buffalo.age && <p>Age: {buffalo.age} months</p>}
              <p>Feed Cost: ₹{buffalo.feed_cost_per_day}/day</p>
              {buffalo.lactation_start_date && (
                <p>Lactation: {new Date(buffalo.lactation_start_date).toLocaleDateString()}</p>
              )}
            </div>

            <div className="flex space-x-2">
              <button
                onClick={() => handleViewAnalytics(buffalo)}
                className="flex-1 btn-secondary text-sm flex items-center justify-center space-x-1"
              >
                <TrendingUp size={16} />
                <span>Analytics</span>
              </button>
              <button
                onClick={() => handleDelete(buffalo.id)}
                className="p-2 text-red-600 hover:bg-red-50 rounded"
              >
                <Trash2 size={18} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {buffaloList.length === 0 && (
        <div className="text-center py-12 bg-white rounded-lg">
          <p className="text-gray-500">No buffalos found. Add your first buffalo to get started.</p>
        </div>
      )}

      {/* Analytics Modal */}
      {analytics && selectedBuffalo && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4">
            <h2 className="text-2xl font-bold mb-4">{selectedBuffalo.tag_number} - Analytics</h2>
            
            <div className="grid grid-cols-2 gap-4 mb-6">
              <div className="bg-blue-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600">Daily Average</p>
                <p className="text-2xl font-bold text-blue-600">{analytics.daily_average} L</p>
              </div>
              <div className="bg-green-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600">7-Day Average</p>
                <p className="text-2xl font-bold text-green-600">{analytics.week_average} L</p>
              </div>
              <div className="bg-yellow-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600">30-Day Average</p>
                <p className="text-2xl font-bold text-yellow-600">{analytics.month_average} L</p>
              </div>
              <div className="bg-purple-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600">Lifetime Total</p>
                <p className="text-2xl font-bold text-purple-600">{analytics.lifetime_total} L</p>
              </div>
            </div>

            {analytics.days_in_lactation && (
              <div className="bg-gray-50 p-4 rounded-lg mb-4">
                <p className="text-sm text-gray-600">Days in Lactation</p>
                <p className="text-xl font-bold">{analytics.days_in_lactation} days</p>
              </div>
            )}

            <button onClick={() => {setAnalytics(null); setSelectedBuffalo(null);}} className="w-full btn-primary">
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default BuffalosPage;
