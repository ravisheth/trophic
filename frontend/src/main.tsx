import ReactDOM from 'react-dom/client';
import App from './App';

// Removed StrictMode to prevent double WebSocket connections and animation frame issues
ReactDOM.createRoot(document.getElementById('root')!).render(<App />);
