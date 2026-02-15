import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { CartProvider } from './context/CartContext';
import Navbar from './components/Navbar';
import SearchPage from './pages/SearchPage';
import ResultsPage from './pages/ResultsPage';
import StatusPage from './pages/StatusPage';
import ConfirmationPage from './pages/ConfirmationPage';
import CartPage from './pages/CartPage';

function App() {
  return (
    <BrowserRouter>
      <CartProvider>
        <div style={{
          minHeight: '100vh',
          background: '#f9fafb',
          fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
        }}>
          <Navbar />
          <Routes>
            <Route path="/" element={<SearchPage />} />
            <Route path="/results/:runId" element={<ResultsPage />} />
            <Route path="/status/:runId" element={<StatusPage />} />
            <Route path="/confirmation/:runId" element={<ConfirmationPage />} />
            <Route path="/cart" element={<CartPage />} />
          </Routes>
        </div>
      </CartProvider>
    </BrowserRouter>
  );
}

export default App;
