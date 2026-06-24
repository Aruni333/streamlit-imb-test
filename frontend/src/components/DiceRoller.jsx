import { useState, useCallback } from 'react';
import './DiceRoller.css';

// [row, col] positions in a 3×3 grid (1-indexed) matching a real die face
const PIP_POSITIONS = {
  1: [[2, 2]],
  2: [[1, 1], [3, 3]],
  3: [[1, 1], [2, 2], [3, 3]],
  4: [[1, 1], [1, 3], [3, 1], [3, 3]],
  5: [[1, 1], [1, 3], [2, 2], [3, 1], [3, 3]],
  6: [[1, 1], [1, 3], [2, 1], [2, 3], [3, 1], [3, 3]],
};

function Die({ value, rolling }) {
  const pips = PIP_POSITIONS[value] || [];
  return (
    <div className={`die${rolling ? ' rolling' : ''}`}>
      <div className="die-face">
        {pips.map(([row, col], i) => (
          <span key={i} className="pip" style={{ gridRow: row, gridColumn: col }} />
        ))}
      </div>
    </div>
  );
}

export default function DiceRoller() {
  const [dice, setDice] = useState([1, 1]);
  const [rolling, setRolling] = useState(false);
  const [result, setResult] = useState(null);

  const roll = useCallback(() => {
    if (rolling) return;
    setRolling(true);
    setResult(null);

    const interval = setInterval(() => {
      setDice([
        Math.ceil(Math.random() * 6),
        Math.ceil(Math.random() * 6),
      ]);
    }, 80);

    setTimeout(() => {
      clearInterval(interval);
      const final = [
        Math.ceil(Math.random() * 6),
        Math.ceil(Math.random() * 6),
      ];
      setDice(final);
      setRolling(false);
      setResult(final);
    }, 1600);
  }, [rolling]);

  return (
    <div className="card dice-roller">
      <h2>Roll the Dice</h2>

      <div className="dice-area">
        <Die value={dice[0]} rolling={rolling} />
        <Die value={dice[1]} rolling={rolling} />
      </div>

      {result && !rolling && (
        <div className="dice-result">
          <div className="result-item">
            <span className="result-label">Die 1</span>
            <span className="result-value">{result[0]}</span>
          </div>
          <div className="result-divider" />
          <div className="result-item">
            <span className="result-label">Die 2</span>
            <span className="result-value">{result[1]}</span>
          </div>
          <div className="result-divider" />
          <div className="result-item result-sum">
            <span className="result-label">Sum</span>
            <span className="result-value">{result[0] + result[1]}</span>
          </div>
        </div>
      )}

      <button className="btn-roll" onClick={roll} disabled={rolling}>
        {rolling ? 'Rolling…' : result ? 'Roll Again' : 'Roll Dice'}
      </button>
    </div>
  );
}
