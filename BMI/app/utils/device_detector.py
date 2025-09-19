"""
设备检测工具
Device Detection Utility
"""

import re
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class DeviceDetector:
    """设备检测器"""
    
    def __init__(self):
        # 设备类型检测规则
        self.device_patterns = {
            'mobile': [
                r'Mobile|Android|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini',
                r'webOS|Windows Phone|Kindle|Silk|Opera Mobi'
            ],
            'tablet': [
                r'iPad|Android(?!.*Mobile)|Tablet|PlayBook|Silk'
            ],
            'desktop': [
                r'Windows|Macintosh|Linux|CrOS'
            ]
        }
        
        # 浏览器检测规则
        self.browser_patterns = {
            'Chrome': r'Chrome/(\d+\.\d+)',
            'Firefox': r'Firefox/(\d+\.\d+)',
            'Safari': r'Safari/(\d+\.\d+)',
            'Edge': r'Edge/(\d+\.\d+)',
            'Internet Explorer': r'MSIE (\d+\.\d+)|Trident/.*rv:(\d+\.\d+)',
            'Opera': r'Opera/(\d+\.\d+)|OPR/(\d+\.\d+)'
        }
        
        # 操作系统检测规则
        self.os_patterns = {
            'Windows': r'Windows NT (\d+\.\d+)',
            'macOS': r'Mac OS X (\d+[._]\d+)',
            'iOS': r'OS (\d+_\d+)',
            'Android': r'Android (\d+\.\d+)',
            'Linux': r'Linux',
            'Chrome OS': r'CrOS'
        }

    async def parse(self, user_agent: str) -> Dict[str, Optional[str]]:
        """解析用户代理字符串"""
        try:
            if not user_agent:
                return self._default_result()
            
            # 检测设备类型
            device_type = await self._detect_device_type(user_agent)
            
            # 检测浏览器
            browser_name, browser_version = await self._detect_browser(user_agent)
            
            # 检测操作系统
            os_name, os_version = await self._detect_os(user_agent)
            
            return {
                'device_type': device_type,
                'browser_name': browser_name,
                'browser_version': browser_version,
                'os_name': os_name,
                'os_version': os_version,
                'user_agent': user_agent
            }
            
        except Exception as e:
            logger.error(f"Error parsing user agent: {str(e)}")
            return self._default_result()

    async def _detect_device_type(self, user_agent: str) -> str:
        """检测设备类型"""
        try:
            # 首先检查是否是移动设备
            for pattern in self.device_patterns['mobile']:
                if re.search(pattern, user_agent, re.IGNORECASE):
                    return 'mobile'
            
            # 检查是否是平板设备
            for pattern in self.device_patterns['tablet']:
                if re.search(pattern, user_agent, re.IGNORECASE):
                    return 'tablet'
            
            # 检查是否是桌面设备
            for pattern in self.device_patterns['desktop']:
                if re.search(pattern, user_agent, re.IGNORECASE):
                    return 'desktop'
            
            # 默认为未知
            return 'unknown'
            
        except Exception as e:
            logger.error(f"Error detecting device type: {str(e)}")
            return 'unknown'

    async def _detect_browser(self, user_agent: str) -> tuple[Optional[str], Optional[str]]:
        """检测浏览器名称和版本"""
        try:
            for browser_name, pattern in self.browser_patterns.items():
                match = re.search(pattern, user_agent, re.IGNORECASE)
                if match:
                    # 获取版本号
                    version = None
                    for group in match.groups():
                        if group:
                            version = group
                            break
                    
                    return browser_name, version
            
            return None, None
            
        except Exception as e:
            logger.error(f"Error detecting browser: {str(e)}")
            return None, None

    async def _detect_os(self, user_agent: str) -> tuple[Optional[str], Optional[str]]:
        """检测操作系统名称和版本"""
        try:
            for os_name, pattern in self.os_patterns.items():
                match = re.search(pattern, user_agent, re.IGNORECASE)
                if match:
                    # 获取版本号
                    version = None
                    for group in match.groups():
                        if group:
                            version = group.replace('_', '.')
                            break
                    
                    return os_name, version
            
            return None, None
            
        except Exception as e:
            logger.error(f"Error detecting OS: {str(e)}")
            return None, None

    def _default_result(self) -> Dict[str, Optional[str]]:
        """返回默认结果"""
        return {
            'device_type': 'unknown',
            'browser_name': None,
            'browser_version': None,
            'os_name': None,
            'os_version': None,
            'user_agent': None
        }

    async def is_mobile(self, user_agent: str) -> bool:
        """判断是否为移动设备"""
        device_info = await self.parse(user_agent)
        return device_info['device_type'] in ['mobile', 'tablet']

    async def is_bot(self, user_agent: str) -> bool:
        """判断是否为机器人"""
        bot_patterns = [
            r'bot|crawler|spider|scraper|fetcher',
            r'googlebot|bingbot|slurp|duckduckbot',
            r'facebookexternalhit|twitterbot|linkedinbot',
            r'whatsapp|telegram|skype',
            r'postman|curl|wget|httpie'
        ]
        
        if not user_agent:
            return False
        
        for pattern in bot_patterns:
            if re.search(pattern, user_agent, re.IGNORECASE):
                return True
        
        return False

    async def get_detailed_info(self, user_agent: str) -> Dict[str, any]:
        """获取详细的设备信息"""
        try:
            basic_info = await self.parse(user_agent)
            
            # 扩展信息
            extended_info = {
                **basic_info,
                'is_mobile': await self.is_mobile(user_agent),
                'is_bot': await self.is_bot(user_agent),
                'capabilities': await self._detect_capabilities(user_agent)
            }
            
            return extended_info
            
        except Exception as e:
            logger.error(f"Error getting detailed device info: {str(e)}")
            return self._default_result()

    async def _detect_capabilities(self, user_agent: str) -> Dict[str, bool]:
        """检测设备功能"""
        capabilities = {
            'javascript': True,  # 现代浏览器基本都支持
            'cookies': True,     # 现代浏览器基本都支持
            'touch': False,
            'webgl': False,
            'websocket': False
        }
        
        try:
            # 检测触摸支持
            if re.search(r'touch|mobile|tablet', user_agent, re.IGNORECASE):
                capabilities['touch'] = True
            
            # 检测WebGL支持（基于浏览器版本估算）
            if re.search(r'Chrome/([3-9]\d|[1-9]\d\d)', user_agent, re.IGNORECASE):
                capabilities['webgl'] = True
            elif re.search(r'Firefox/([1-9]\d|[4-9])', user_agent, re.IGNORECASE):
                capabilities['webgl'] = True
            elif re.search(r'Safari/(\d+)', user_agent, re.IGNORECASE):
                capabilities['webgl'] = True
            
            # 检测WebSocket支持（现代浏览器基本都支持）
            if not re.search(r'MSIE [1-9]\.', user_agent, re.IGNORECASE):
                capabilities['websocket'] = True
            
            return capabilities
            
        except Exception as e:
            logger.error(f"Error detecting capabilities: {str(e)}")
            return capabilities


class UserAgentAnalyzer:
    """用户代理分析器"""
    
    def __init__(self):
        self.detector = DeviceDetector()
        
    async def analyze_user_agents(self, user_agents: list[str]) -> Dict[str, any]:
        """批量分析用户代理"""
        try:
            results = {
                'total_count': len(user_agents),
                'device_types': {},
                'browsers': {},
                'operating_systems': {},
                'mobile_percentage': 0,
                'bot_percentage': 0
            }
            
            mobile_count = 0
            bot_count = 0
            
            for ua in user_agents:
                if not ua:
                    continue
                    
                info = await self.detector.parse(ua)
                
                # 统计设备类型
                device_type = info['device_type']
                results['device_types'][device_type] = results['device_types'].get(device_type, 0) + 1
                
                # 统计浏览器
                browser = info['browser_name']
                if browser:
                    results['browsers'][browser] = results['browsers'].get(browser, 0) + 1
                
                # 统计操作系统
                os_name = info['os_name']
                if os_name:
                    results['operating_systems'][os_name] = results['operating_systems'].get(os_name, 0) + 1
                
                # 统计移动设备
                if await self.detector.is_mobile(ua):
                    mobile_count += 1
                
                # 统计机器人
                if await self.detector.is_bot(ua):
                    bot_count += 1
            
            # 计算百分比
            if results['total_count'] > 0:
                results['mobile_percentage'] = round(mobile_count / results['total_count'] * 100, 2)
                results['bot_percentage'] = round(bot_count / results['total_count'] * 100, 2)
            
            return results
            
        except Exception as e:
            logger.error(f"Error analyzing user agents: {str(e)}")
            return {
                'total_count': 0,
                'device_types': {},
                'browsers': {},
                'operating_systems': {},
                'mobile_percentage': 0,
                'bot_percentage': 0,
                'error': str(e)
            }

    async def get_popular_devices(self, user_agents: list[str], limit: int = 10) -> list[Dict[str, any]]:
        """获取最受欢迎的设备组合"""
        try:
            device_combinations = {}
            
            for ua in user_agents:
                if not ua:
                    continue
                    
                info = await self.detector.parse(ua)
                
                # 创建设备组合标识
                combination = f"{info['os_name'] or 'Unknown'} - {info['browser_name'] or 'Unknown'}"
                
                if combination not in device_combinations:
                    device_combinations[combination] = {
                        'combination': combination,
                        'count': 0,
                        'os_name': info['os_name'],
                        'browser_name': info['browser_name'],
                        'browser_version': info['browser_version'],
                        'device_type': info['device_type']
                    }
                
                device_combinations[combination]['count'] += 1
            
            # 排序并返回Top N
            sorted_combinations = sorted(
                device_combinations.values(),
                key=lambda x: x['count'],
                reverse=True
            )
            
            return sorted_combinations[:limit]
            
        except Exception as e:
            logger.error(f"Error getting popular devices: {str(e)}")
            return []