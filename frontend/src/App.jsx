import { Routes, Route, Navigate } from 'react-router-dom';
import Login from './pages/Login';
import AdminDashboard from './pages/admin/AdminDashboard';
import {
  Customers, Agents, Projects, Properties, Bookings, Loans, EMISchedule, Payments,
  Cancellations, Documents, PropertyImages, Performance, Reports, DealMap
} from './pages/admin/Pages';
import { CustomerDashboard, MyProfile, AvailableProperties, InterestedProperties, MyBookings, MyLoans, MyEMI, MyPayments } from './pages/customer/CustomerPages';
import { AgentDashboard, AgentCustomers, AgentBookings, AgentProperties, AgentPayments, AgentDealMap } from './pages/agent/AgentPages';

function Guard({ role, children }) {
  const u = JSON.parse(localStorage.getItem('user') || '{}');
  return u.role === role ? children : <Navigate to="/" />;
}

export default function App() {
  return <Routes>
    <Route path="/" element={<Login />} />

    <Route path="/admin" element={<Guard role="ADMIN"><AdminDashboard /></Guard>} />
    <Route path="/admin/customers" element={<Guard role="ADMIN"><Customers /></Guard>} />
    <Route path="/admin/agents" element={<Guard role="ADMIN"><Agents /></Guard>} />
    <Route path="/admin/performance" element={<Guard role="ADMIN"><Performance /></Guard>} />
    <Route path="/admin/deal-map" element={<Guard role="ADMIN"><DealMap /></Guard>} />
    <Route path="/admin/projects" element={<Guard role="ADMIN"><Projects /></Guard>} />
    <Route path="/admin/properties" element={<Guard role="ADMIN"><Properties /></Guard>} />
    <Route path="/admin/bookings" element={<Guard role="ADMIN"><Bookings /></Guard>} />
    <Route path="/admin/loans" element={<Guard role="ADMIN"><Loans /></Guard>} />
    <Route path="/admin/emis" element={<Guard role="ADMIN"><EMISchedule /></Guard>} />
    <Route path="/admin/payments" element={<Guard role="ADMIN"><Payments /></Guard>} />
    <Route path="/admin/cancellations" element={<Guard role="ADMIN"><Cancellations /></Guard>} />
    <Route path="/admin/documents" element={<Guard role="ADMIN"><Documents /></Guard>} />
    <Route path="/admin/property-images" element={<Guard role="ADMIN"><PropertyImages /></Guard>} />
    <Route path="/admin/reports" element={<Guard role="ADMIN"><Reports /></Guard>} />

    <Route path="/customer" element={<Guard role="CUSTOMER"><CustomerDashboard /></Guard>} />
    <Route path="/customer/profile" element={<Guard role="CUSTOMER"><MyProfile /></Guard>} />
    <Route path="/customer/properties" element={<Guard role="CUSTOMER"><AvailableProperties /></Guard>} />
    <Route path="/customer/interested" element={<Guard role="CUSTOMER"><InterestedProperties /></Guard>} />
    <Route path="/customer/bookings" element={<Guard role="CUSTOMER"><MyBookings /></Guard>} />
    <Route path="/customer/loans" element={<Guard role="CUSTOMER"><MyLoans /></Guard>} />
    <Route path="/customer/emis" element={<Guard role="CUSTOMER"><MyEMI /></Guard>} />
    <Route path="/customer/payments" element={<Guard role="CUSTOMER"><MyPayments /></Guard>} />

    <Route path="/agent" element={<Guard role="AGENT"><AgentDashboard /></Guard>} />
    <Route path="/agent/customers" element={<Guard role="AGENT"><AgentCustomers /></Guard>} />
    <Route path="/agent/bookings" element={<Guard role="AGENT"><AgentBookings /></Guard>} />
    <Route path="/agent/deal-map" element={<Guard role="AGENT"><AgentDealMap /></Guard>} />
    <Route path="/agent/properties" element={<Guard role="AGENT"><AgentProperties /></Guard>} />
    <Route path="/agent/payments" element={<Guard role="AGENT"><AgentPayments /></Guard>} />

    <Route path="*" element={<Navigate to="/" />} />
  </Routes>;
}
