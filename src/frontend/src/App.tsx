import React, { useState, useEffect } from 'react';
import './App.css';

interface Scenario {
  id: string;
  title: string;
  background: string;
  boss_requests: string[];
}

interface GameSession {
  session_id: string;
  scenario_id: string;
  org_template: string;
  created_at: string;
  status: string;
  issue_id?: string;
  guild?: string;
}

interface GameProgress {
  session_id: string;
  status: string;
  current_step?: string;
  minds_active: number;
  pr_url?: string;
}

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [selectedScenario, setSelectedScenario] = useState<Scenario | null>(null);
  const [orgTemplate, setOrgTemplate] = useState<'speed' | 'quality'>('quality');
  const [session, setSession] = useState<GameSession | null>(null);
  const [issueTitle, setIssueTitle] = useState('');
  const [issueBody, setIssueBody] = useState('');
  const [progress, setProgress] = useState<GameProgress | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchScenarios();
  }, []);

  useEffect(() => {
    if (session && session.status === 'processing') {
      const interval = setInterval(() => {
        fetchProgress(session.session_id);
      }, 5000);
      return () => clearInterval(interval);
    }
  }, [session]);

  const fetchScenarios = async () => {
    try {
      const response = await fetch(`${API_URL}/scenarios`);
      const data = await response.json();
      setScenarios(data);
      if (data.length > 0) {
        setSelectedScenario(data[0]);
      }
    } catch (error) {
      console.error('Failed to fetch scenarios:', error);
    }
  };

  const startGame = async () => {
    if (!selectedScenario) return;
    setLoading(true);
    try {
      const response = await fetch(
        `${API_URL}/game/start?scenario_id=${selectedScenario.id}&org_template=${orgTemplate}`,
        { method: 'POST' }
      );
      const data = await response.json();
      setSession(data);
    } catch (error) {
      console.error('Failed to start game:', error);
    } finally {
      setLoading(false);
    }
  };

  const submitIssue = async () => {
    if (!session) return;
    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/game/${session.session_id}/issue`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: issueTitle, body: issueBody })
      });
      const data = await response.json();
      setSession({ ...session, status: 'processing', issue_id: data.issue_id });
      setIssueTitle('');
      setIssueBody('');
    } catch (error) {
      console.error('Failed to submit issue:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchProgress = async (sessionId: string) => {
    try {
      const response = await fetch(`${API_URL}/game/${sessionId}/status`);
      const data = await response.json();
      setProgress(data);
      if (data.status === 'completed') {
        setSession({ ...session!, status: 'completed' });
      }
    } catch (error) {
      console.error('Failed to fetch progress:', error);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🎮 dev-vendor-sim</h1>
        <p>発注者シミュレーションゲーム - AIに指示を出すスキルを磨こう</p>
      </header>

      <main className="container">
        {!session && (
          <div className="scenario-selection">
            <h2>📋 シナリオ選択</h2>
            {selectedScenario && (
              <div className="scenario-card">
                <h3>{selectedScenario.title}</h3>
                <p className="background">{selectedScenario.background}</p>

                <div className="org-template-selection">
                  <h4>⚙️ 開発組織を選択</h4>
                  <div className="template-options">
                    <label className={orgTemplate === 'quality' ? 'selected' : ''}>
                      <input
                        type="radio"
                        name="orgTemplate"
                        value="quality"
                        checked={orgTemplate === 'quality'}
                        onChange={(e) => setOrgTemplate(e.target.value as 'quality')}
                      />
                      <div className="template-card">
                        <h5>💎 Quality Guild (Easy)</h5>
                        <p>Guildmaster + Designer + Implementer + Reviewer</p>
                        <ul>
                          <li>✅ 優秀なチーム、大まかな指示でOK</li>
                          <li>⚠️ 時間かかる、高コスト</li>
                        </ul>
                      </div>
                    </label>

                    <label className={orgTemplate === 'speed' ? 'selected' : ''}>
                      <input
                        type="radio"
                        name="orgTemplate"
                        value="speed"
                        checked={orgTemplate === 'speed'}
                        onChange={(e) => setOrgTemplate(e.target.value as 'speed')}
                      />
                      <div className="template-card">
                        <h5>⚡ Speed Guild (Hard)</h5>
                        <p>Guildmaster + Implementer のみ</p>
                        <ul>
                          <li>✅ 速い、安い</li>
                          <li>⚠️ 弱いチーム、詳細な指示が必要</li>
                        </ul>
                      </div>
                    </label>
                  </div>
                </div>

                <button onClick={startGame} disabled={loading} className="btn-primary">
                  {loading ? '準備中...' : 'ゲーム開始'}
                </button>
              </div>
            )}
          </div>
        )}

        {session && session.status === 'waiting_issue' && selectedScenario && (
          <div className="issue-creation">
            <h2>📝 上長からの依頼</h2>
            <div className="boss-requests">
              {selectedScenario.boss_requests.map((request, idx) => (
                <div key={idx} className="boss-request">
                  <span className="boss-icon">👔</span>
                  <p>「{request}」</p>
                </div>
              ))}
            </div>

            <div className="guild-info">
              <p>選択した組織: <strong>{session.guild}</strong></p>
            </div>

            <h3>Issue を作成</h3>
            <div className="issue-form">
              <input
                type="text"
                placeholder="Issue タイトル"
                value={issueTitle}
                onChange={(e) => setIssueTitle(e.target.value)}
                className="input-title"
              />
              <textarea
                placeholder="Issue 本文（開発チームへの指示を具体的に書いてください）"
                value={issueBody}
                onChange={(e) => setIssueBody(e.target.value)}
                rows={10}
                className="input-body"
              />
              <button
                onClick={submitIssue}
                disabled={loading || !issueTitle || !issueBody}
                className="btn-primary"
              >
                {loading ? '送信中...' : 'Issue を投入'}
              </button>
            </div>
          </div>
        )}

        {session && session.status === 'processing' && (
          <div className="progress-view">
            <h2>⚙️ 開発中...</h2>
            {progress && (
              <div className="progress-info">
                <p className="status">ステータス: {progress.current_step}</p>
                <p className="minds">稼働中の Mind: {progress.minds_active}</p>
                {progress.pr_url && (
                  <p className="pr-link">
                    <a href={progress.pr_url} target="_blank" rel="noopener noreferrer">
                      Pull Request を確認
                    </a>
                  </p>
                )}
              </div>
            )}
            <div className="loading-animation">
              <div className="spinner"></div>
            </div>
          </div>
        )}

        {session && session.status === 'completed' && (
          <div className="completion-view">
            <h2>✅ 完了</h2>
            <p>開発が完了しました。上長による採点を待っています...</p>
            <button onClick={() => setSession(null)} className="btn-secondary">
              新しいゲームを始める
            </button>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
