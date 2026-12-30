import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { LandingPage } from './pages/LandingPage';
import { ResearcherDashboard } from './pages/ResearcherDashboard';
import { ResearcherLoginPage } from './pages/ResearcherLoginPage';
import { ResearcherRegisterPage } from './pages/ResearcherRegisterPage';
import { StudentDashboard } from './pages/StudentDashboard';

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/student" element={<StudentDashboard />} />
        <Route path="/researcher/login" element={<ResearcherLoginPage />} />
        <Route path="/researcher/register" element={<ResearcherRegisterPage />} />
        <Route path="/researcher/dashboard" element={<ResearcherDashboard />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
