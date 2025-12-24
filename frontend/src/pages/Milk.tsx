import React, { useEffect, useState } from 'react';
import { milk, buffalos } from '../api';
import { MilkCollection, Buffalo } from '../types';
import { Plus } from 'lucide-react';

const MilkPage: React.FC = () => {
  const [collections, setCollections] = useState<MilkCollection[]>([]);
  const [buffaloList, setBuffaloList] = useState<Buffalo[]>([]);
  const [todayTotal, setTodayTotal] = useState<number>(0);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    buffalo_id: '',
    date: new Date().toISOString().split('T')[0],
    time: 'morning',
    quantity_liters: '',
    fat_percentage: '',
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [collectionsData, buffalosData, todayData] = await Promise.all([
        milk.getAll({ limit: 50 }),
        buffalos.getAll('active'),
        milk.getToday(),
      ]);
      setCollections(collectionsData);
      setBuffaloList(buffalosData);
      setTodayTotal(todayData.total_liters);
    } catch (error) {
      console.error('Failed to load data:', error);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await milk.create({
        buffalo_id: parseInt(formData.buffalo_id),
        date: formData.date,
        time: formData.time,
        quantity_liters: parseFloat(formData.quantity_liters),
        fat_percentage: formData.fat_percentage ? parseFloat(formData.fat_percentage) : undefined,
      });
      setShowForm(false);
      setFormData({
        buffalo_id: '',
        date: new Date().toISOString().split('T')[0],
        time: 'morning',
        quantity_liters: '',
        fat_percentage: '',
      });
      loadData();
    } catch (error) {
      console.error('Failed to create milk collection:', error);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Milk Collection</h1>
        <button onClick={() => setShowForm(!showForm)} className="btn-primary flex items-center space-x-2">
          <Plus size={20} />
          <span>Log Collection</span>
        </button>
      </div>

      {/* Today's Total */}
      <div className="card bg-gradient-to-r from-blue-50 to-blue-100">
        <h2 className="text-lg font-semibold text-gray-700 mb-2">Today's Total Collection</h2>
        <p className="text-4xl font-bold text-blue-600">{todayTotal} Liters</p>
      </div>

      {/* Form */}
      {showForm && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Log Milk Collection</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Buffalo</label>
                <select
                  value={formData.buffalo_id}
                  onChange={(e) => setFormData({ ...formData, buffalo_id: e.target.value })}
                  className="input"
                  required
                >
                  <option value="">Select Buffalo</option>
                  {buffaloList.map((b) => (
                    <option key={b.id} value={b.id}>
                      {b.tag_number} - {b.breed}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="label">Date</label>
                <input
                  type="date"
                  value={formData.date}
                  onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                  className="input"
                  required
                />
              </div>

              <div>
                <label className="label">Time</label>
                <select
                  value={formData.time}
                  onChange={(e) => setFormData({ ...formData, time: e.target.value })}
                  className="input"
                  required
                >
                  <option value="morning">Morning</option>
                  <option value="evening">Evening</option>
                </select>
              </div>

              <div>
                <label className="label">Quantity (Liters)</label>
                <input
                  type="number"
                  step="0.1"
                  value={formData.quantity_liters}
                  onChange={(e) => setFormData({ ...formData, quantity_liters: e.target.value })}
                  className="input"
                  placeholder="0.0"
                  required
                />
              </div>

              <div>
                <label className="label">Fat % (Optional)</label>
                <input
                  type="number"
                  step="0.1"
                  value={formData.fat_percentage}
                  onChange={(e) => setFormData({ ...formData, fat_percentage: e.target.value })}
                  className="input"
                  placeholder="0.0"
                />
              </div>
            </div>

            <div className="flex space-x-2">
              <button type="submit" className="btn-primary">Submit</button>
              <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Collections Table */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recent Collections</h2>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Buffalo</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Time</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Quantity</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Fat %</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {collections.map((collection) => (
                <tr key={collection.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm">{new Date(collection.date).toLocaleDateString()}</td>
                  <td className="px-4 py-3 text-sm">{collection.buffalo_id}</td>
                  <td className="px-4 py-3 text-sm capitalize">{collection.time}</td>
                  <td className="px-4 py-3 text-sm font-medium">{collection.quantity_liters} L</td>
                  <td className="px-4 py-3 text-sm">{collection.fat_percentage || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default MilkPage;
