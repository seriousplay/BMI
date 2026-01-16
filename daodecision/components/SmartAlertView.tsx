import React, { useState, useEffect } from 'react';
import { SmartAlert } from '../types';

/**
 * 智能预警中心
 * 显示基于大运流年的时机提醒
 */

interface SmartAlertViewProps {
  onBack?: () => void;
}

export const SmartAlertView: React.FC<SmartAlertViewProps> = ({ onBack }) => {
  const [alerts, setAlerts] = useState<SmartAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'pending' | 'acknowledged'>('pending');

  useEffect(() => {
    loadAlerts();
  }, []);

  const loadAlerts = async () => {
    setLoading(true);
    try {
      // TODO: 实现获取预警列表的API
      // const data = await getSmartAlerts();
      // setAlerts(data);
      
      // 暂时使用模拟数据
      setAlerts([]);
    } catch (error) {
      console.error('加载预警失败', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAcknowledge = async (alertId: string) => {
    try {
      // TODO: 实现确认预警的API
      // await acknowledgeAlert(alertId);
      
      setAlerts(prev => 
        prev.map(alert => 
          alert.id === alertId 
            ? { ...alert, status: 'acknowledged' as const, acknowledgedAt: Date.now() }
            : alert
        )
      );
    } catch (error) {
      console.error('确认预警失败', error);
      alert('操作失败，请重试');
    }
  };

  const getAlertIcon = (type: string) => {
    const icons: Record<string, string> = {
      opportunity: '🌟',
      warning: '⚠️',
      reminder: '📌',
      transition: '🔄'
    };
    return icons[type] || '📢';
  };

  const getPriorityColor = (priority: string) => {
    const colors: Record<string, string> = {
      high: '#ef4444',
      medium: '#f59e0b',
      low: '#10b981'
    };
    return colors[priority] || '#6b7280';
  };

  const getStatusLabel = (status: string) => {
    const labels: Record<string, string> = {
      pending: '待处理',
      acknowledged: '已确认',
      acted: '已行动',
      dismissed: '已忽略'
    };
    return labels[status] || status;
  };

  const getTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      opportunity: '机遇',
      warning: '提醒',
      reminder: '事项',
      transition: '转换'
    };
    return labels[type] || type;
  };

  const filteredAlerts = alerts.filter(alert => {
    if (filter === 'all') return true;
    if (filter === 'pending') return alert.status === 'pending';
    if (filter === 'acknowledged') return alert.status === 'acknowledged';
    return true;
  });

  return (
    <div className="smart-alert-view">
      <div className="header">
        <button className="back-button" onClick={onBack}>
          ← 返回
        </button>
        <h1>智能预警</h1>
        <p className="subtitle">基于你的大运流年，把握关键时机</p>
      </div>

      {/* 过滤器 */}
      <div className="filter-bar">
        <button 
          className={`filter-button ${filter === 'pending' ? 'active' : ''}`}
          onClick={() => setFilter('pending')}
        >
          待处理 ({alerts.filter(a => a.status === 'pending').length})
        </button>
        <button 
          className={`filter-button ${filter === 'acknowledged' ? 'active' : ''}`}
          onClick={() => setFilter('acknowledged')}
        >
          已确认 ({alerts.filter(a => a.status === 'acknowledged').length})
        </button>
        <button 
          className={`filter-button ${filter === 'all' ? 'active' : ''}`}
          onClick={() => setFilter('all')}
        >
          全部 ({alerts.length})
        </button>
      </div>

      {loading ? (
        <div className="loading">加载中...</div>
      ) : filteredAlerts.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">🔔</div>
          <h3>
            {filter === 'pending' ? '暂无待处理的预警' : 
             filter === 'acknowledged' ? '暂无已确认的预警' : 
             '暂无预警记录'}
          </h3>
          <p>
            {filter === 'pending' 
              ? '系统会在占卜时为你分析相关预警'
              : '完成占卜后，系统会根据你的大运流年生成预警'}
          </p>
        </div>
      ) : (
        <div className="alert-list">
          {filteredAlerts.map(alert => (
            <div key={alert.id} className="alert-card">
              <div className="alert-header">
                <div className="alert-type">
                  <span className="type-icon">{getAlertIcon(alert.type)}</span>
                  <span className="type-label">{getTypeLabel(alert.type)}</span>
                </div>
                <div className="alert-priority" style={{ backgroundColor: getPriorityColor(alert.priority) }}>
                  {alert.priority === 'high' ? '高' :
                   alert.priority === 'medium' ? '中' : '低'}
                </div>
              </div>

              <div className="alert-content">
                <h3>{alert.title}</h3>
                <p className="alert-description">{alert.description}</p>

                {alert.suggestedActions && alert.suggestedActions.length > 0 && (
                  <div className="suggested-actions">
                    <h4>建议行动：</h4>
                    <ul>
                      {alert.suggestedActions.map((action, index) => (
                        <li key={index}>{action}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* 上下文信息 */}
                {(alert.relatedDecade || alert.relatedYear) && (
                  <div className="alert-context">
                    {alert.relatedDecade && (
                      <span className="context-tag">
                        大运：{alert.relatedDecade}岁
                      </span>
                    )}
                    {alert.relatedYear && (
                      <span className="context-tag">
                        流年：{alert.relatedYear}年
                      </span>
                    )}
                  </div>
                )}

                {/* 信心度 */}
                {alert.confidence && (
                  <div className="confidence-indicator">
                    <span className="confidence-label">AI信心度：</span>
                    <div className="confidence-bar">
                      <div 
                        className="confidence-fill"
                        style={{ width: `${alert.confidence}%` }}
                      />
                    </div>
                    <span className="confidence-value">{alert.confidence}%</span>
                  </div>
                )}
              </div>

              {/* 来源和时间 */}
              <div className="alert-footer">
                <div className="alert-source">
                  <span className="source-label">来源：</span>
                  {alert.source === 'dadian' ? '大运' :
                   alert.source === 'liunian' ? '流年' :
                   alert.source === 'pattern' ? '决策模式' : 'AI分析'}
                </div>
                <div className="alert-time">
                  {new Date(alert.createdAt).toLocaleDateString()}
                </div>
              </div>

              {/* 操作按钮 */}
              {alert.status === 'pending' && (
                <div className="alert-actions">
                  <button 
                    className="acknowledge-button"
                    onClick={() => handleAcknowledge(alert.id)}
                  >
                    我已了解
                  </button>
                  <button 
                    className="dismiss-button"
                    onClick={() => {/* TODO: 实现忽略功能 */}}
                  >
                    暂不关注
                  </button>
                </div>
              )}

              {alert.status === 'acknowledged' && (
                <div className="alert-status">
                  <span className="status-icon">✓</span>
                  <span>{getStatusLabel(alert.status)}</span>
                  {alert.acknowledgedAt && (
                    <span className="status-time">
                      {new Date(alert.acknowledgedAt).toLocaleString()}
                    </span>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
