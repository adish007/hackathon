import { useState } from 'react';
import UserForm from './components/UserForm';
import ChatInterface from './components/ChatInterface';
import './App.css';

interface User {
  name: string;
  email: string;
  creditCards: string[];
}

function App() {
  const [user, setUser] = useState<User | null>(null);

  const handleFormSubmit = (userData: User) => {
    setUser(userData);
  };

  const handleReset = () => {
    setUser(null);
  };

  return (
    <div className="app">
      {!user ? (
        <UserForm onSubmit={handleFormSubmit} />
      ) : (
        <ChatInterface user={user} onReset={handleReset} />
      )}
    </div>
  );
}

export default App;


