import React, { useEffect, useState } from 'react';
import { payments } from '../api';
import { Payment } from '../types';
import { Plus, DollarSign } from 'lucide-react';

const PaymentsPage: React.FC = () => {
  const [paymentList, setPaymentList] = useState<Payment[]>([]);
  const [todaySummary, setTodaySummary] = useState<any>(null);
  const [outstanding, setOutstanding] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [paymentsData, todayData, outstandingData] = await Promise.all([
        payments.getAll({ limit: 50 }),
        payments.getTodaySummary(),
        payments.getOutstanding(),
      ]);
      setPaymentList(paymentsData);
      setTodaySummary(todayData);
      setOutstanding(outstandingData);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading payments...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Payments</h1>
        <button className="btn-primary flex items-center space-x-2">
          <Plus size={20} />
          <span>Record Payment</span>
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card bg-gradient-to-r from-green-50 to-green-100">
          <div className="flex items-center space-x-3 mb-2">
            <DollarSign size={24} className="text-green-600" />
            <h3 className="font-semibold text-gray-700">Today's Collection</h3>
          </div>
          <p className="text-3xl font-bold text-green-600">
            ₹{todaySummary?.total_collected?.toLocaleString() || 0}
          </p>
          <p className="text-sm text-gray-600 mt-1">
            {todaySummary?.payment_count || 0} payments
          </p>
        </div>

        <div className="card bg-gradient-to-r from-red-50 to-red-100">
          <div className="flex items-center space-x-3 mb-2">
            <DollarSign size={24} className="text-red-600" />
            <h3 className="font-semibold text-gray-700">Outstanding Dues</h3>
          </div>
          <p className="text-3xl font-bold text-red-600">
            ₹{outstanding?.total_outstanding?.toLocaleString() || 0}
          </p>
          <p className="text-sm text-gray-600 mt-1">
            {outstanding?.customer_count || 0} customers
          </p>
        </div>

        <div className="card bg-gradient-to-r from-blue-50 to-blue-100">
          <h3 className="font-semibold text-gray-700 mb-2">Payment Methods</h3>
          {todaySummary?.by_mode?.map((mode: any) => (
            <div key={mode.mode} className="flex justify-between text-sm mb-1">
              <span className="capitalize text-gray-600">{mode.mode}:</span>
              <span className="font-semibold">₹{mode.total.toLocaleString()}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Payments */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recent Payments</h2>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Customer</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Amount</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Mode</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Reference</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {paymentList.map((payment) => (
                <tr key={payment.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm">{new Date(payment.date).toLocaleDateString()}</td>
                  <td className="px-4 py-3 text-sm">Customer #{payment.customer_id}</td>
                  <td className="px-4 py-3 text-sm font-semibold text-green-600">
                    ₹{payment.amount.toLocaleString()}
                  </td>
                  <td className="px-4 py-3 text-sm capitalize">
                    <span className={`px-2 py-1 rounded-full text-xs ${
                      payment.mode === 'cash' ? 'bg-yellow-100 text-yellow-800' :
                      payment.mode === 'upi' ? 'bg-blue-100 text-blue-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {payment.mode}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {payment.reference_number || '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Outstanding Dues */}
      {outstanding && outstanding.customers && outstanding.customers.length > 0 && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4 text-red-600">Outstanding Dues</h2>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-red-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Customer</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Phone</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Total Amount</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Paid</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Outstanding</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {outstanding.customers.slice(0, 10).map((customer: any) => (
                  <tr key={customer.customer_id} className="hover:bg-gray-50">
                    <td className="px-4 py-3 text-sm font-medium">{customer.customer_name}</td>
                    <td className="px-4 py-3 text-sm">{customer.phone || '-'}</td>
                    <td className="px-4 py-3 text-sm">₹{customer.total_amount.toLocaleString()}</td>
                    <td className="px-4 py-3 text-sm text-green-600">₹{customer.total_paid.toLocaleString()}</td>
                    <td className="px-4 py-3 text-sm font-semibold text-red-600">
                      ₹{customer.outstanding.toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default PaymentsPage;
