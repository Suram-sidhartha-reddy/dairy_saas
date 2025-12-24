import React, { useEffect, useState } from 'react';
import { dashboard } from '../api';
import { DashboardData } from '../types';
import {
  TrendingUp,
  TrendingDown,
  Milk,
  DollarSign,
  AlertCircle,
  Award,
  Users,
  Beef,
} from 'lucide-react';

const Dashboard: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    try {
      const result = await dashboard.getData();
      setData(result);
    } catch (err: any) {
      setError('Failed to load dashboard data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-xl text-gray-600">Loading dashboard...</div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
        {error}
      </div>
    );
  }

  const MetricCard = ({
    title,
    value,
    subtitle,
    icon: Icon,
    trend,
    color = 'primary',
  }: {
    title: string;
    value: string | number;
    subtitle?: string;
    icon: any;
    trend?: 'up' | 'down';
    color?: 'primary' | 'green' | 'red' | 'yellow' | 'blue';
  }) => {
    const colorClasses = {
      primary: 'bg-primary-50 text-primary-600',
      green: 'bg-green-50 text-green-600',
      red: 'bg-red-50 text-red-600',
      yellow: 'bg-yellow-50 text-yellow-600',
      blue: 'bg-blue-50 text-blue-600',
    };

    return (
      <div className="card hover:shadow-lg transition-shadow">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <p className="text-sm text-gray-600 mb-1">{title}</p>
            <h3 className="text-3xl font-bold text-gray-900">{value}</h3>
            {subtitle && <p className="text-sm text-gray-500 mt-1">{subtitle}</p>}
          </div>
          <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
            <Icon size={24} />
          </div>
        </div>
        {trend && (
          <div className="mt-3 flex items-center">
            {trend === 'up' ? (
              <TrendingUp size={16} className="text-green-600 mr-1" />
            ) : (
              <TrendingDown size={16} className="text-red-600 mr-1" />
            )}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <button onClick={loadDashboard} className="btn-secondary">
          Refresh
        </button>
      </div>

      {/* Today's Overview */}
      <div>
        <h2 className="text-xl font-semibold text-gray-800 mb-4">Today's Overview</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <MetricCard
            title="Milk Collected"
            value={`${data.today_milk} L`}
            icon={Milk}
            color="blue"
          />
          <MetricCard
            title="Deliveries Completed"
            value={data.today_deliveries}
            icon={Users}
            color="green"
          />
          <MetricCard
            title="Money Collected"
            value={`₹${data.money_collected_today.toLocaleString()}`}
            icon={DollarSign}
            color="green"
          />
          <MetricCard
            title="Today's Profit"
            value={`₹${data.profit_today.toLocaleString()}`}
            subtitle={`Expenses: ₹${data.total_expenses_today}`}
            icon={data.profit_today >= 0 ? TrendingUp : TrendingDown}
            color={data.profit_today >= 0 ? 'green' : 'red'}
          />
        </div>
      </div>

      {/* Monthly Performance */}
      <div>
        <h2 className="text-xl font-semibold text-gray-800 mb-4">This Month</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <MetricCard
            title="Monthly Profit"
            value={`₹${data.profit_month.toLocaleString()}`}
            subtitle={`Expenses: ₹${data.total_expenses_month}`}
            icon={TrendingUp}
            color={data.profit_month >= 0 ? 'green' : 'red'}
          />
          <MetricCard
            title="Outstanding Dues"
            value={`₹${data.money_pending.toLocaleString()}`}
            icon={AlertCircle}
            color="yellow"
          />
          <MetricCard
            title="Wastage Loss"
            value={`₹${data.wastage_month.toLocaleString()}`}
            subtitle={`Today: ₹${data.wastage_today}`}
            icon={AlertCircle}
            color="red"
          />
          <MetricCard
            title="Active Buffalos"
            value={data.active_buffalos}
            subtitle={`${data.active_customers} Active Customers`}
            icon={Beef}
            color="primary"
          />
        </div>
      </div>

      {/* Performance Highlights */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Best Buffalo */}
        <div className="card">
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2 bg-green-100 rounded-lg">
              <Award size={24} className="text-green-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-800">Best Performer</h3>
          </div>
          {data.best_buffalo ? (
            <div className="bg-green-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">Buffalo</p>
              <p className="text-2xl font-bold text-green-700">
                {data.best_buffalo.tag_number}
              </p>
              <p className="text-sm text-gray-600 mt-2">
                7-day avg: <span className="font-semibold">{data.best_buffalo.average} L</span>
              </p>
            </div>
          ) : (
            <p className="text-gray-500">No data available</p>
          )}
        </div>

        {/* Worst Buffalo */}
        <div className="card">
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2 bg-red-100 rounded-lg">
              <AlertCircle size={24} className="text-red-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-800">Needs Attention</h3>
          </div>
          {data.worst_buffalo ? (
            <div className="bg-red-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">Buffalo</p>
              <p className="text-2xl font-bold text-red-700">
                {data.worst_buffalo.tag_number}
              </p>
              <p className="text-sm text-gray-600 mt-2">
                7-day avg: <span className="font-semibold">{data.worst_buffalo.average} L</span>
              </p>
            </div>
          ) : (
            <p className="text-gray-500">No data available</p>
          )}
        </div>
      </div>

      {/* Business Health Summary */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Business Health</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Revenue Rate</p>
            <p className="text-2xl font-bold text-gray-900">
              {data.money_pending > 0
                ? Math.round(
                    (data.money_collected_today /
                      (data.money_collected_today + data.money_pending)) *
                      100
                  )
                : 100}
              %
            </p>
          </div>
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Profit Margin (Month)</p>
            <p className="text-2xl font-bold text-gray-900">
              {data.total_expenses_month > 0
                ? Math.round(
                    (data.profit_month /
                      (data.profit_month + data.total_expenses_month)) *
                      100
                  )
                : 0}
              %
            </p>
          </div>
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Production Today</p>
            <p className="text-2xl font-bold text-gray-900">{data.today_milk} L</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
