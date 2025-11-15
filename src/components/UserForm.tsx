import { useState } from 'react';
import './UserForm.css';

interface User {
  name: string;
  email: string;
  creditCards: string[];
}

interface UserFormProps {
  onSubmit: (user: User) => void;
}

function UserForm({ onSubmit }: UserFormProps) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [creditCardInput, setCreditCardInput] = useState('');
  const [creditCards, setCreditCards] = useState<string[]>([]);

  const handleAddCard = () => {
    if (creditCardInput.trim() && !creditCards.includes(creditCardInput.trim())) {
      setCreditCards([...creditCards, creditCardInput.trim()]);
      setCreditCardInput('');
    }
  };

  const handleRemoveCard = (index: number) => {
    setCreditCards(creditCards.filter((_, i) => i !== index));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (name.trim() && email.trim() && creditCards.length > 0) {
      onSubmit({ name, email, creditCards });
    }
  };

  return (
    <div className="user-form-container">
      <div className="user-form-card">
        <h1>Credit Card Advisor</h1>
        <p className="subtitle">Get personalized credit card recommendations</p>
        
        <form onSubmit={handleSubmit} className="user-form">
          <div className="form-group">
            <label htmlFor="name">Name</label>
            <input
              type="text"
              id="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Enter your name"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              type="email"
              id="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="creditCard">Credit Cards</label>
            <div className="credit-card-input-group">
              <input
                type="text"
                id="creditCard"
                value={creditCardInput}
                onChange={(e) => setCreditCardInput(e.target.value)}
                onKeyPress={(e) => {
                  if (e.key === 'Enter') {
                    e.preventDefault();
                    handleAddCard();
                  }
                }}
                placeholder="Enter credit card name (e.g., Chase Sapphire Preferred)"
              />
              <button
                type="button"
                onClick={handleAddCard}
                className="add-button"
              >
                Add
              </button>
            </div>
            
            {creditCards.length > 0 && (
              <div className="credit-cards-list">
                {creditCards.map((card, index) => (
                  <div key={index} className="credit-card-tag">
                    <span>{card}</span>
                    <button
                      type="button"
                      onClick={() => handleRemoveCard(index)}
                      className="remove-button"
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <button
            type="submit"
            className="submit-button"
            disabled={!name.trim() || !email.trim() || creditCards.length === 0}
          >
            Start Chatting
          </button>
        </form>
      </div>
    </div>
  );
}

export default UserForm;


