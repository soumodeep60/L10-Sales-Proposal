import React, { useEffect, useState } from 'react';
import { api } from '../api.js';

export default function Progress() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => { api.progress().then(setData).catch((e) => setError(e.message)); }, []);

  if (error) return <p className="error">{error}</p>;
  if (!data) {
    return <div className="progress-loading"><span /><p>Loading progress</p></div>;
  }

  return (
    <section className="progress-page">
      <div className="progress-heading">
        <div>
          <p className="eyebrow">Capstone readiness</p>
          <h1>Progress</h1>
        </div>
        {data.generated_at && <span className="checked-at">Checked {data.generated_at}</span>}
      </div>

      {!data.days?.length ? (
        <div className="progress-empty">
          <span>✓</span>
          <h2>No progress report generated yet</h2>
          <p>Run the local progress checker to calculate Day 2 and later build status.</p>
        </div>
      ) : (
        <>
          <div className="progress-summary">
            {data.days.map((day) => (
              <div className={`summary-card ${day.status}`} key={day.day}>
                <span>Activity {day.day}</span>
                <strong>{day.status === 'locked' ? 'Locked' : `${day.auto_points}/${day.auto_max}`}</strong>
                <small>{day.title}</small>
              </div>
            ))}
          </div>

          <div className="progress-days">
            {data.days.map((day) => (
              <div className="progress-day" key={day.day}>
                <div className="progress-day-heading">
                  <div>
                    <p className="eyebrow">Activity {day.day}</p>
                    <h2>{day.title}</h2>
                  </div>
                  <span className={`day-status ${day.status}`}>
                    {day.status === 'locked' ? 'Locked' : `${day.auto_points}/${day.auto_max} automated`}
                  </span>
                </div>

                {day.status !== 'locked' && (
                  <div className="check-list">
                    {day.checks.map((check) => (
                      <div className="check-row" key={check.n}>
                        <span className={`check-status ${check.status}`}>
                          {check.status === 'pass' ? '✓' : check.status === 'fail' ? '!' : '·'}
                        </span>
                        <div className="check-copy">
                          <strong>{check.check}</strong>
                          {check.note && <small>{check.note}</small>}
                        </div>
                        <span className={`check-kind ${check.kind}`}>{check.kind}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
