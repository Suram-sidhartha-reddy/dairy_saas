import React, { useEffect, useState } from 'react';
import { customers } from '../api';
import { Customer } from '../types';
import { Plus, Phone, MapPin } from 'lucide-react';

const CustomersPage: React.FC = () => {
  const [customerList, setCustomerList] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCustomers();
  }, []);

  const loadCustomers = async () => {
    try {
      const data = await customers.getAll(true);
      setCustomerList(data);
    } catch (error) {
      console.error('Failed to load customers:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading customers...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Customers</h1>
        <button className="btn-primary flex items-center space-x-2">
          <Plus size={20} />
          <span>Add Customer</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {customerList.map((customer) => (
          <div key={customer.id} className="card hover:shadow-lg transition-shadow">
            <div className="flex items-start justify-between mb-3">
              <h3 className="text-xl font-bold text-gray-900">{customer.name}</h3>
              <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                Active
              </span>
            </div>

            <div className="space-y-2 text-sm text-gray-600">
              {customer.phone && (
                <div className="flex items-center space-x-2">
                  <Phone size={16} />
                  <span>{customer.phone}</span>
                </div>
              )}
              {customer.address && (
                <div className="flex items-center space-x-2">
                  <MapPin size={16} />
                  <span className="line-clamp-1">{customer.address}</span>
                </div>
              )}
              <div className="pt-2 border-t border-gray-200">
                <p>Daily: {customer.daily_quantity} L @ ₹{customer.price_per_liter}/L</p>
                <p className="font-semibold text-gray-900">
                  Monthly: ₹{(customer.daily_quantity * customer.price_per_liter * 30).toFixed(2)}
                </p>
              </div>
            </div>

            <div className="mt-4 pt-4 border-t border-gray-200">
              <button className="w-full btn-secondary text-sm">View Details</button>
            </div>
          </div>
        ))}
      </div>

      {customerList.length === 0 && (
        <div className="text-center py-12 bg-white rounded-lg">
          <p className="text-gray-500">No customers found.</p>
        </div>
      )}
    </div>
  );
};

export default CustomersPage;
