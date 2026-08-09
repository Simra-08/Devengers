import { useCallback, useEffect, useState } from "react";
import Header from "./components/Header.jsx";
import UploadSection from "./components/UploadSection.jsx";
import SummarySection from "./components/SummarySection.jsx";
import CountsSection from "./components/CountsSection.jsx";
import TasksSection from "./components/TasksSection.jsx";
import { fetchDashboard } from "./api.js";

export default function App() {
  const [dashboard, setDashboard] = useState(null);
  const [counts, setCounts] = useState({ today: 0, upcoming: 0, overdue: 0 });

  const loadDashboard = useCallback(async () => {
    try {
      const data = await fetchDashboard();
      setDashboard(data);
      setCounts(data.counts);
    } catch (error) {
      console.error(error);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  return (
    <div className="app">
      <Header />
      <UploadSection onUploaded={loadDashboard} />
      <SummarySection />
      <CountsSection counts={counts} />
      <TasksSection dashboard={dashboard} onRefresh={loadDashboard} onChanged={loadDashboard} />
    </div>
  );
}
