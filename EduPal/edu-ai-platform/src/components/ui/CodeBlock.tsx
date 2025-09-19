import React, { useState, useCallback } from 'react';
import { Button, Tooltip, message, Typography } from 'antd';
import { 
  CopyOutlined, 
  CheckOutlined, 
  DownloadOutlined,
  ExpandOutlined,
  CompressOutlined 
} from '@ant-design/icons';

const { Text } = Typography;

interface CodeBlockProps {
  code: string;
  language?: string;
  fileName?: string;
  showLineNumbers?: boolean;
  showCopyButton?: boolean;
  showDownloadButton?: boolean;
  showExpandButton?: boolean;
  maxHeight?: number;
  theme?: 'light' | 'dark';
  fontSize?: number;
  className?: string;
  onCopy?: (code: string) => void;
  onDownload?: (code: string, fileName?: string) => void;
}

const CodeBlock: React.FC<CodeBlockProps> = ({
  code,
  language = 'text',
  fileName,
  showLineNumbers = true,
  showCopyButton = true,
  showDownloadButton = false,
  showExpandButton = true,
  maxHeight = 400,
  theme = 'light',
  fontSize = 14,
  className,
  onCopy,
  onDownload,
}) => {
  const [copied, setCopied] = useState(false);
  const [expanded, setExpanded] = useState(false);

  // 复制代码
  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
      message.success('代码已复制到剪贴板');
      onCopy?.(code);
    } catch (error) {
      message.error('复制失败，请手动复制');
    }
  }, [code, onCopy]);

  // 下载代码文件
  const handleDownload = useCallback(() => {
    const blob = new Blob([code], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = fileName || `code.${getFileExtension(language)}`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    onDownload?.(code, fileName);
  }, [code, fileName, language, onDownload]);

  // 切换展开/折叠
  const handleToggleExpand = useCallback(() => {
    setExpanded(!expanded);
  }, [expanded]);

  // 根据语言获取文件扩展名
  const getFileExtension = (lang: string): string => {
    const extensions: Record<string, string> = {
      javascript: 'js',
      typescript: 'ts',
      python: 'py',
      java: 'java',
      cpp: 'cpp',
      c: 'c',
      html: 'html',
      css: 'css',
      sql: 'sql',
      json: 'json',
      xml: 'xml',
      yaml: 'yml',
      markdown: 'md',
      shell: 'sh',
      bash: 'sh',
      php: 'php',
      go: 'go',
      rust: 'rs',
      swift: 'swift',
      kotlin: 'kt',
    };
    return extensions[lang.toLowerCase()] || 'txt';
  };

  // 获取语言显示名称
  const getLanguageDisplayName = (lang: string): string => {
    const names: Record<string, string> = {
      javascript: 'JavaScript',
      typescript: 'TypeScript',
      python: 'Python',
      java: 'Java',
      cpp: 'C++',
      c: 'C',
      html: 'HTML',
      css: 'CSS',
      sql: 'SQL',
      json: 'JSON',
      xml: 'XML',
      yaml: 'YAML',
      markdown: 'Markdown',
      shell: 'Shell',
      bash: 'Bash',
      php: 'PHP',
      go: 'Go',
      rust: 'Rust',
      swift: 'Swift',
      kotlin: 'Kotlin',
    };
    return names[lang.toLowerCase()] || lang.toUpperCase();
  };

  // 语法高亮（简单实现，实际项目建议使用 Prism.js 或 highlight.js）
  const highlightCode = (codeText: string, lang: string): string => {
    // 这里只是简单示例，实际应该使用专业的语法高亮库
    return codeText
      .replace(/\/\/.*$/gm, '<span class="text-green-600">$&</span>')
      .replace(/\/\*[\s\S]*?\*\//gm, '<span class="text-green-600">$&</span>')
      .replace(/(function|const|let|var|if|else|for|while|return|class|import|export)/g, 
        '<span class="text-blue-600 font-semibold">$1</span>')
      .replace(/(['"`])((?:(?!\1)[^\\]|\\.)*)(\1)/g, 
        '<span class="text-red-500">$&</span>');
  };

  // 分割代码行
  const codeLines = code.split('\n');

  // 计算实际高度
  const actualHeight = expanded ? 'auto' : `${maxHeight}px`;
  const shouldShowExpand = codeLines.length > 15; // 超过15行显示展开按钮

  return (
    <div className={`relative border rounded-lg overflow-hidden ${theme === 'dark' ? 'bg-gray-900 border-gray-700' : 'bg-gray-50 border-gray-200'} ${className || ''}`}>
      {/* 头部工具栏 */}
      <div className={`flex items-center justify-between px-4 py-2 border-b ${theme === 'dark' ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'}`}>
        <div className="flex items-center space-x-2">
          <Text strong className="text-sm">
            {getLanguageDisplayName(language)}
          </Text>
          {fileName && (
            <Text type="secondary" className="text-xs">
              {fileName}
            </Text>
          )}
        </div>
        
        <div className="flex items-center space-x-1">
          {showExpandButton && shouldShowExpand && (
            <Tooltip title={expanded ? '折叠代码' : '展开代码'}>
              <Button
                type="text"
                size="small"
                icon={expanded ? <CompressOutlined /> : <ExpandOutlined />}
                onClick={handleToggleExpand}
              />
            </Tooltip>
          )}
          
          {showDownloadButton && (
            <Tooltip title="下载代码">
              <Button
                type="text"
                size="small"
                icon={<DownloadOutlined />}
                onClick={handleDownload}
              />
            </Tooltip>
          )}
          
          {showCopyButton && (
            <Tooltip title={copied ? '已复制!' : '复制代码'}>
              <Button
                type="text"
                size="small"
                icon={copied ? <CheckOutlined /> : <CopyOutlined />}
                onClick={handleCopy}
                className={copied ? 'text-green-500' : ''}
              />
            </Tooltip>
          )}
        </div>
      </div>

      {/* 代码内容 */}
      <div
        className="overflow-auto"
        style={{ maxHeight: actualHeight, fontSize: `${fontSize}px` }}
      >
        <pre className={`p-4 m-0 font-mono leading-relaxed ${theme === 'dark' ? 'text-gray-100' : 'text-gray-800'}`}>
          {showLineNumbers ? (
            <div className="flex">
              {/* 行号 */}
              <div className={`select-none pr-4 text-right ${theme === 'dark' ? 'text-gray-500' : 'text-gray-400'}`} style={{ minWidth: '3em' }}>
                {codeLines.map((_, index) => (
                  <div key={index}>{index + 1}</div>
                ))}
              </div>
              
              {/* 代码内容 */}
              <div className="flex-1">
                {codeLines.map((line, index) => (
                  <div 
                    key={index}
                    dangerouslySetInnerHTML={{ 
                      __html: highlightCode(line || ' ', language) 
                    }}
                  />
                ))}
              </div>
            </div>
          ) : (
            <div
              dangerouslySetInnerHTML={{ 
                __html: highlightCode(code, language) 
              }}
            />
          )}
        </pre>
      </div>
      
      {/* 渐变遮罩（折叠状态下） */}
      {!expanded && shouldShowExpand && (
        <div 
          className={`absolute bottom-0 left-0 right-0 h-8 pointer-events-none ${
            theme === 'dark' 
              ? 'bg-gradient-to-t from-gray-900 to-transparent' 
              : 'bg-gradient-to-t from-gray-50 to-transparent'
          }`}
        />
      )}
    </div>
  );
};

export default CodeBlock;