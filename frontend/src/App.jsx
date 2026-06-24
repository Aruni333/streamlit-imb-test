import './App.css';
import DiceRoller from './components/DiceRoller';
import WeatherLookup from './components/WeatherLookup';

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>Dice &amp; Weather</h1>
        <p>Roll the dice or look up the temperature anywhere in the world</p>
      </header>
      <main className="app-main">
        <DiceRoller />
        <WeatherLookup />
      </main>
    </div>
  );
}

export default App;
