import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Buffalos from './pages/Buffalos';
import Milk from './pages/Milk';
import Customers from './pages/Customers';
import Payments from './pages/Payments';
import Expenses from './pages/Expenses';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/*"
            element={
              <ProtectedRoute>
                <Layout>
                  <Routes>
                    <Route path="/dashboard" element={<Dashboard />} />
                    <Route path="/buffalos" element={<Buffalos />} />
                    <Route path="/milk" element={<Milk />} />
                    <Route path="/customers" element={<Customers />} />
                    <Route path="/deliveries" element={<div className="text-center py-12"><h2 className="text-2xl font-bold">Deliveries</h2><p className="text-gray-600 mt-2">Coming soon...</p></div>} />
                    <Route path="/payments" element={<Payments />} />
                    <Route path="/expenses" element={<Expenses />} />
                    <Route path="/reports" element={<div className="text-center py-12"><h2 className="text-2xl font-bold">Reports</h2><p className="text-gray-600 mt-2">Coming soon...</p></div>} />
                    <Route path="/" element={<Navigate to="/dashboard" replace />} />
                  </Routes>
                </Layout>
              </ProtectedRoute>
            }
          />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
