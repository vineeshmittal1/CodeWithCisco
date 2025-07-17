import { Route, BrowserRouter as Router, Routes } from "react-router-dom";
import Login from "./components/Login";
import Home from "./pages/Home";
import TicketGeneration from "./pages/TicketGeneration";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/tickets" element={<TicketGeneration />} />
      </Routes>
    </Router>
  );
}

export default App;
