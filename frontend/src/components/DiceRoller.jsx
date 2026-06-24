import { useState, useCallback, useRef, useEffect } from 'react';
import './DiceRoller.css';

const PIPS = {
  1: [[2, 2]],
  2: [[1, 1], [3, 3]],
  3: [[1, 1], [2, 2], [3, 3]],
  4: [[1, 1], [1, 3], [3, 1], [3, 3]],
  5: [[1, 1], [1, 3], [2, 2], [3, 1], [3, 3]],
  6: [[1, 1], [1, 3], [2, 1], [2, 3], [3, 1], [3, 3]],
};

// [rotateX, rotateY] degrees to bring each face value to the front
const FACE_ROT = {
  1: [0,    0],
  2: [0,  -90],
  3: [90,   0],
  4: [-90,  0],
  5: [0,   90],
  6: [0,  180],
};

const easeOut = (t) => 1 - Math.pow(1 - t, 3);

function Face({ v }) {
  return (
    <div className="face-pips">
      {PIPS[v].map(([r, c], i) => (
        <span key={i} className="pip" style={{ gridRow: r, gridColumn: c }} />
      ))}
    </div>
  );
}

function Die({ cubeRef }) {
  return (
    <div className="die-scene">
      <div className="die-cube" ref={cubeRef}>
        <div className="die-face f-front"><Face v={1} /></div>
        <div className="die-face f-back"><Face v={6} /></div>
        <div className="die-face f-right"><Face v={2} /></div>
        <div className="die-face f-left"><Face v={5} /></div>
        <div className="die-face f-top"><Face v={3} /></div>
        <div className="die-face f-bottom"><Face v={4} /></div>
      </div>
    </div>
  );
}

export default function DiceRoller() {
  const [rolling, setRolling] = useState(false);
  const [result, setResult] = useState(null);
  const ref1 = useRef(null);
  const ref2 = useRef(null);
  const rafRef = useRef(null);
  // Accumulated rotation so each roll continues from where the last one ended
  const accRot = useRef([[0, 0], [0, 0]]);

  useEffect(() => () => { if (rafRef.current) cancelAnimationFrame(rafRef.current); }, []);

  const roll = useCallback(() => {
    if (rolling) return;
    setRolling(true);
    setResult(null);
    if (rafRef.current) cancelAnimationFrame(rafRef.current);

    const values = [Math.ceil(Math.random() * 6), Math.ceil(Math.random() * 6)];
    const cubeRefs = [ref1, ref2];
    const start = accRot.current.map((r) => [...r]);
    // Add 2 full X-spins + 3 full Y-spins on top of the target face rotation
    const end = values.map((v, i) => [
      start[i][0] + 720  + FACE_ROT[v][0],
      start[i][1] + 1080 + FACE_ROT[v][1],
    ]);

    const duration = 1800;
    const t0 = performance.now();

    const frame = (now) => {
      const t = Math.min((now - t0) / duration, 1);
      const e = easeOut(t);
      cubeRefs.forEach((ref, i) => {
        if (!ref.current) return;
        const x = start[i][0] + (end[i][0] - start[i][0]) * e;
        const y = start[i][1] + (end[i][1] - start[i][1]) * e;
        ref.current.style.transform = `rotateX(${x}deg) rotateY(${y}deg)`;
      });
      if (t < 1) {
        rafRef.current = requestAnimationFrame(frame);
      } else {
        accRot.current = end;
        setRolling(false);
        setResult(values);
      }
    };
    rafRef.current = requestAnimationFrame(frame);
  }, [rolling]);

  return (
    <div className="card dice-roller">
      <h2>Roll the Dice</h2>
      <div className="dice-area">
        <Die cubeRef={ref1} />
        <Die cubeRef={ref2} />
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
