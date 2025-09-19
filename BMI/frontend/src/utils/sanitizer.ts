/**
 * 内容消毒工具
 * 防止XSS攻击，确保用户输入和AI响应的安全性
 */

import DOMPurify from 'dompurify'

/**
 * 消毒HTML内容，移除潜在的恶意脚本
 * @param content 待消毒的内容
 * @returns 安全的HTML内容
 */
export const sanitizeHtml = (content: string): string => {
  return DOMPurify.sanitize(content, {
    ALLOWED_TAGS: [
      'p', 'br', 'strong', 'em', 'u', 'ol', 'ul', 'li', 
      'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote',
      'code', 'pre', 'span', 'div'
    ],
    ALLOWED_ATTR: ['class', 'style'],
    KEEP_CONTENT: true,
    RETURN_DOM: false,
    RETURN_DOM_FRAGMENT: false,
    SANITIZE_DOM: true
  })
}

/**
 * 消毒纯文本内容，移除所有HTML标签
 * @param content 待消毒的内容
 * @returns 纯文本内容
 */
export const sanitizeText = (content: string): string => {
  return DOMPurify.sanitize(content, {
    ALLOWED_TAGS: [],
    ALLOWED_ATTR: [],
    KEEP_CONTENT: true
  })
}

/**
 * 消毒AI聊天响应内容
 * 允许基本格式化但移除危险元素
 * @param content AI响应内容
 * @returns 安全的格式化内容
 */
export const sanitizeAIResponse = (content: string): string => {
  return DOMPurify.sanitize(content, {
    ALLOWED_TAGS: [
      'p', 'br', 'strong', 'em', 'code', 'pre', 
      'ol', 'ul', 'li', 'blockquote', 'span'
    ],
    ALLOWED_ATTR: [],
    KEEP_CONTENT: true,
    FORBID_TAGS: ['script', 'object', 'embed', 'form', 'input'],
    FORBID_ATTR: ['onclick', 'onerror', 'onload', 'onmouseover']
  })
}

/**
 * 验证用户输入内容的安全性
 * @param input 用户输入
 * @returns 是否安全
 */
export const validateInput = (input: string): boolean => {
  const dangerousPatterns = [
    /<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi,
    /javascript:/gi,
    /on\w+\s*=/gi,
    /data:text\/html/gi,
    /vbscript:/gi
  ]
  
  return !dangerousPatterns.some(pattern => pattern.test(input))
}

export default {
  sanitizeHtml,
  sanitizeText, 
  sanitizeAIResponse,
  validateInput
}