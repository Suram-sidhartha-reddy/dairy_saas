import React, { useEffect, useState } from 'react';
import { expenses } from '../api';
import { Expense } from '../types';
import { Plus, TrendingUp } from 'lucide-react';

const ExpensesPage: React.FC = () => {
  const [expenseList, setExpenseList] = useState<Expense[]>([]);
  const [todaySummary, setTodaySummary] = useState<any>(null);
  const [monthlySummary, setMonthlySummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [expensesData, todayData, monthlyData] = await Promise.all([
        expenses.getAll({ limit: 50 }),
        expenses.getTodaySummary(),
        expenses.getMonthlySummary(),
      ]);
      setExpenseList(expensesData);
      setTodaySummary(todayData);
      setMonthlySummary(monthlyData);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading expenses...</div>;
  }

  const getCategoryColor = (category: string) => {
    const colors: any = {
      feed: 'bg-yellow-100 text-yellow-800',
      vet: 'bg-red-100 text-red-800',
      medicine: 'bg-pink-100 text-pink-800',
      labour: 'bg-blue-100 text-blue-800',
      electricity: 'bg-purple-100 text-purple-800',
      transport: 'bg-green-100 text-green-800',
      other: 'bg-gray-100 text-gray-800',
    };
    return colors[category] || colors.other;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Expenses</h1>
        <button className="btn-primary flex items-center space-x-2">
          <Plus size={20} />
          <span>Add Expense</span>
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card bg-gradient-to-r from-orange-50 to-orange-100">
          <div className="flex items-center space-x-3 mb-2">
            <TrendingUp size={24} className="text-orange-600" />
            <h3 className="font-semibold text-gray-700">Today's Expenses</h3>
          </div>
          <p className="text-3xl font-bold text-orange-600">
            ₹{todaySummary?.total_expenses?.toLocaleString() || 0}
          </p>
          {todaySummary?.by_category && (
            <div className="mt-3 space-y-1">
              {todaySummary.by_category.map((cat: any) => (
                <div key={cat.category} className="flex justify-between text-sm">
                  <span className="capitalize text-gray-600">{cat.category}:</span>
                  <span className="font-semibold">₹{cat.total.toLocaleString()}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card bg-gradient-to-r from-red-50 to-red-100">
          <div className="flex items-center space-x-3 mb-2">
            <TrendingUp size={24} className="text-red-600" />
            <h3 className="font-semibold text-gray-700">Monthly Expenses</h3>
          </div>
          <p className="text-3xl font-bold text-red-600">
            ₹{monthlySummary?.total_expenses?.toLocaleString() || 0}
          </p>
          {monthlySummary?.by_category && (
            <div className="mt-3 grid grid-cols-2 gap-2">
              {monthlySummary.by_category.slice(0, 4).map((cat: any) => (
                <div key={cat.category} className="text-sm">
                  <span className="capitalize text-gray-600">{cat.category}:</span>
                  <span className="font-semibold ml-1">₹{cat.total.toLocaleString()}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Recent Expenses */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recent Expenses</h2>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Category</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Amount</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {expenseList.map((expense) => (
                <tr key={expense.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm">{new Date(expense.date).toLocaleDateString()}</td>
                  <td className="px-4 py-3 text-sm">
                    <span className={`px-2 py-1 rounded-full text-xs capitalize ${getCategoryColor(expense.category)}`}>
                      {expense.category}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {expense.description || expense.notes || '-'}
                  </td>
                  <td className="px-4 py-3 text-sm font-semibold text-red-600">
                    ₹{expense.amount.toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Category Breakdown */}
      {monthlySummary?.by_category && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Monthly Breakdown by Category</h2>
          <div className="space-y-3">
            {monthlySummary.by_category.map((cat: any) => {
              const percentage = (cat.total / monthlySummary.total_expenses) * 100;
              return (
                <div key={cat.category}>
                  <div className="flex justify-between mb-1">
                    <span className="capitalize text-sm font-medium">{cat.category}</span>
                    <span className="text-sm font-semibold">₹{cat.total.toLocaleString()} ({percentage.toFixed(1)}%)</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-primary-600 h-2 rounded-full"
                      style={{ width: `${percentage}%` }}
                    ></div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};

export default ExpensesPage;
