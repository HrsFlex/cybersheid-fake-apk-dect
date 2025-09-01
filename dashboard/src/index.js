import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css'; // It's okay if this file doesn't exist yet
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
