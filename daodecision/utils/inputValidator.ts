import { AppError, ErrorType } from './errorHandler';
import { UserProfile } from '../types';

/**
 * 输入验证工具
 * 防止XSS、SQL注入和无效数据
 */
export class InputValidator {
  /**
   * 验证占卜问题
   */
  static validateDivinationQuestion(question: string): void {
    // 空值检查
    if (!question || question.trim().length === 0) {
      throw new AppError(
        ErrorType.VALIDATION,
        '请输入您的问题',
        'Question is empty'
      );
    }

    // 长度检查
    const trimmed = question.trim();
    if (trimmed.length < 5) {
      throw new AppError(
        ErrorType.VALIDATION,
        '问题至少需要5个字符',
        `Question too short: ${trimmed.length} characters`
      );
    }

    if (trimmed.length > 500) {
      throw new AppError(
        ErrorType.VALIDATION,
        '问题长度不能超过500字',
        `Question too long: ${trimmed.length} characters`
      );
    }

    // XSS防护：检查HTML标签
    const htmlPattern = /<[^>]*>/g;
    if (htmlPattern.test(trimmed)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '问题不能包含HTML标签',
        'HTML tags detected in question'
      );
    }

    // 检查脚本注入
    const scriptPattern = /<script|javascript:|onerror=|onclick=/i;
    if (scriptPattern.test(trimmed)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '问题包含不允许的内容',
        'Script injection detected'
      );
    }
  }

  /**
   * 验证用户档案
   */
  static validateUserProfile(profile: UserProfile): void {
    // 姓名验证
    if (!profile.name || profile.name.trim().length === 0) {
      throw new AppError(
        ErrorType.VALIDATION,
        '请输入姓名',
        'Name is required'
      );
    }

    if (profile.name.length > 50) {
      throw new AppError(
        ErrorType.VALIDATION,
        '姓名长度不能超过50字',
        `Name too long: ${profile.name.length} characters`
      );
    }

    // 防止SQL注入和XSS
    const dangerousPattern = /['";\\<>]/;
    if (dangerousPattern.test(profile.name)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '姓名包含不允许的特殊字符',
        'Dangerous characters in name'
      );
    }

    // 出生日期验证
    if (!profile.birthDate || !/^\d{4}-\d{2}-\d{2}$/.test(profile.birthDate)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生日期格式不正确，应为YYYY-MM-DD',
        'Invalid birth date format'
      );
    }

    const birthDate = new Date(profile.birthDate);
    const now = new Date();
    const minDate = new Date('1900-01-01');

    if (isNaN(birthDate.getTime())) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生日期无效',
        'Invalid birth date'
      );
    }

    if (birthDate > now) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生日期不能晚于今天',
        'Birth date in future'
      );
    }

    if (birthDate < minDate) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生日期不能早于1900年',
        'Birth date too old'
      );
    }

    // 出生时间验证（可选）
    if (profile.birthTime) {
      if (!/^\d{2}:\d{2}$/.test(profile.birthTime)) {
        throw new AppError(
          ErrorType.VALIDATION,
          '出生时间格式不正确，应为HH:MM',
          'Invalid birth time format'
        );
      }

      const [hour, minute] = profile.birthTime.split(':').map(Number);
      if (hour < 0 || hour > 23 || minute < 0 || minute > 59) {
        throw new AppError(
          ErrorType.VALIDATION,
          '出生时间超出有效范围',
          `Invalid time: ${hour}:${minute}`
        );
      }
    }

    // 经纬度验证
    if (typeof profile.longitude !== 'number' ||
        profile.longitude < -180 ||
        profile.longitude > 180) {
      throw new AppError(
        ErrorType.VALIDATION,
        '经度超出有效范围（-180至180）',
        `Invalid longitude: ${profile.longitude}`
      );
    }

    if (typeof profile.latitude !== 'number' ||
        profile.latitude < -90 ||
        profile.latitude > 90) {
      throw new AppError(
        ErrorType.VALIDATION,
        '纬度超出有效范围（-90至90）',
        `Invalid latitude: ${profile.latitude}`
      );
    }

    // 时区偏移验证
    if (typeof profile.timezoneOffset !== 'number' ||
        profile.timezoneOffset < -12 ||
        profile.timezoneOffset > 14) {
      throw new AppError(
        ErrorType.VALIDATION,
        '时区偏移超出有效范围',
        `Invalid timezone offset: ${profile.timezoneOffset}`
      );
    }

    // 地点名称验证
    if (!profile.locationName || profile.locationName.trim().length === 0) {
      throw new AppError(
        ErrorType.VALIDATION,
        '请输入出生地点',
        'Location name is required'
      );
    }

    if (profile.locationName.length > 100) {
      throw new AppError(
        ErrorType.VALIDATION,
        '地点名称过长',
        `Location name too long: ${profile.locationName.length}`
      );
    }
  }

  /**
   * 通用字符串清理（防XSS）
   */
  static sanitizeString(input: string): string {
    if (!input) return '';

    return input
      .replace(/<[^>]*>/g, '')       // 移除HTML标签
      .replace(/[<>"']/g, '')         // 移除危险字符
      .replace(/javascript:/gi, '')   // 移除javascript:
      .replace(/on\w+=/gi, '')        // 移除事件处理器
      .trim();
  }

  /**
   * 验证数字范围
   */
  static validateNumberRange(
    value: number,
    min: number,
    max: number,
    fieldName: string
  ): void {
    if (typeof value !== 'number' || isNaN(value)) {
      throw new AppError(
        ErrorType.VALIDATION,
        `${fieldName}必须是有效的数字`,
        `Invalid number: ${value}`
      );
    }

    if (value < min || value > max) {
      throw new AppError(
        ErrorType.VALIDATION,
        `${fieldName}必须在${min}到${max}之间`,
        `Value ${value} out of range [${min}, ${max}]`
      );
    }
  }

  /**
   * 验证email格式（如果需要）
   */
  static validateEmail(email: string): void {
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!emailPattern.test(email)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '邮箱格式不正确',
        `Invalid email format: ${email}`
      );
    }

    if (email.length > 254) {
      throw new AppError(
        ErrorType.VALIDATION,
        '邮箱地址过长',
        `Email too long: ${email.length} characters`
      );
    }
  }

  /**
   * 验证URL格式（如果需要）
   */
  static validateURL(url: string): void {
    try {
      new URL(url);
    } catch (error) {
      throw new AppError(
        ErrorType.VALIDATION,
        'URL格式不正确',
        `Invalid URL: ${url}`
      );
    }

    // 只允许http和https协议
    if (!url.startsWith('http://') && !url.startsWith('https://')) {
      throw new AppError(
        ErrorType.VALIDATION,
        'URL必须以http://或https://开头',
        `Invalid URL protocol: ${url}`
      );
    }
  }
}
