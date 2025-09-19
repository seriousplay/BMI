"""
地理位置服务
Geolocation Service
"""

import asyncio
import aiohttp
import logging
from typing import Dict, Optional
from ipaddress import IPv4Address, IPv6Address, AddressValueError
import json

logger = logging.getLogger(__name__)


class GeolocationService:
    """地理位置服务"""
    
    def __init__(self):
        self.cache = {}  # 简单内存缓存
        self.max_cache_size = 10000
        
        # IP地理位置API配置
        self.apis = [
            {
                'name': 'ip-api',
                'url': 'http://ip-api.com/json/{ip}',
                'fields': ['country', 'regionName', 'city', 'lat', 'lon', 'timezone', 'isp'],
                'rate_limit': 150  # 每分钟150次请求
            },
            {
                'name': 'ipapi',
                'url': 'https://ipapi.co/{ip}/json/',
                'fields': ['country_name', 'region', 'city', 'latitude', 'longitude', 'timezone', 'org'],
                'rate_limit': 30000  # 每月30000次请求
            }
        ]
        
        # 私有IP地址范围
        self.private_ranges = [
            ('10.0.0.0', '10.255.255.255'),
            ('172.16.0.0', '172.31.255.255'),
            ('192.168.0.0', '192.168.255.255'),
            ('127.0.0.0', '127.255.255.255'),
            ('169.254.0.0', '169.254.255.255')
        ]

    async def get_location(self, ip_address: str) -> Dict[str, Optional[str]]:
        """获取IP地址的地理位置信息"""
        try:
            if not ip_address:
                return self._default_location()
            
            # 检查缓存
            if ip_address in self.cache:
                logger.debug(f"返回缓存的地理位置信息: {ip_address}")
                return self.cache[ip_address]
            
            # 验证IP地址格式
            if not await self._is_valid_ip(ip_address):
                logger.warning(f"无效的IP地址: {ip_address}")
                return self._default_location()
            
            # 检查是否为私有IP
            if await self._is_private_ip(ip_address):
                logger.debug(f"私有IP地址，返回默认位置: {ip_address}")
                location = self._default_location(is_private=True)
                self._cache_location(ip_address, location)
                return location
            
            # 尝试从多个API获取地理位置
            location = await self._fetch_from_apis(ip_address)
            
            # 缓存结果
            self._cache_location(ip_address, location)
            
            return location
            
        except Exception as e:
            logger.error(f"获取地理位置信息出错 {ip_address}: {str(e)}")
            return self._default_location()

    async def _fetch_from_apis(self, ip_address: str) -> Dict[str, Optional[str]]:
        """从多个API尝试获取地理位置信息"""
        for api in self.apis:
            try:
                location = await self._fetch_from_single_api(api, ip_address)
                if location and location.get('country'):
                    logger.info(f"成功从 {api['name']} 获取位置信息: {ip_address}")
                    return location
            except Exception as e:
                logger.warning(f"从 {api['name']} 获取位置信息失败 {ip_address}: {str(e)}")
                continue
        
        logger.warning(f"所有API都无法获取位置信息: {ip_address}")
        return self._default_location()

    async def _fetch_from_single_api(self, api: Dict, ip_address: str) -> Dict[str, Optional[str]]:
        """从单个API获取地理位置信息"""
        url = api['url'].format(ip=ip_address)
        
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        return await self._parse_api_response(api, data)
                    else:
                        logger.warning(f"API响应状态码错误 {api['name']}: {response.status}")
                        return self._default_location()
                        
        except asyncio.TimeoutError:
            logger.warning(f"API请求超时 {api['name']}: {url}")
            return self._default_location()
        except Exception as e:
            logger.error(f"API请求出错 {api['name']}: {str(e)}")
            return self._default_location()

    async def _parse_api_response(self, api: Dict, data: Dict) -> Dict[str, Optional[str]]:
        """解析API响应数据"""
        try:
            if api['name'] == 'ip-api':
                return {
                    'country': data.get('country'),
                    'region': data.get('regionName'),
                    'city': data.get('city'),
                    'latitude': data.get('lat'),
                    'longitude': data.get('lon'),
                    'timezone': data.get('timezone'),
                    'isp': data.get('isp')
                }
            elif api['name'] == 'ipapi':
                return {
                    'country': data.get('country_name'),
                    'region': data.get('region'),
                    'city': data.get('city'),
                    'latitude': data.get('latitude'),
                    'longitude': data.get('longitude'),
                    'timezone': data.get('timezone'),
                    'isp': data.get('org')
                }
            else:
                # 通用解析
                return {
                    'country': data.get('country') or data.get('country_name'),
                    'region': data.get('region') or data.get('regionName'),
                    'city': data.get('city'),
                    'latitude': data.get('latitude') or data.get('lat'),
                    'longitude': data.get('longitude') or data.get('lon'),
                    'timezone': data.get('timezone'),
                    'isp': data.get('isp') or data.get('org')
                }
        except Exception as e:
            logger.error(f"解析API响应出错 {api['name']}: {str(e)}")
            return self._default_location()

    async def _is_valid_ip(self, ip_address: str) -> bool:
        """验证IP地址格式"""
        try:
            IPv4Address(ip_address)
            return True
        except AddressValueError:
            try:
                IPv6Address(ip_address)
                return True
            except AddressValueError:
                return False

    async def _is_private_ip(self, ip_address: str) -> bool:
        """检查是否为私有IP地址"""
        try:
            ip = IPv4Address(ip_address)
            ip_int = int(ip)
            
            for start_ip, end_ip in self.private_ranges:
                start_int = int(IPv4Address(start_ip))
                end_int = int(IPv4Address(end_ip))
                
                if start_int <= ip_int <= end_int:
                    return True
            
            return False
            
        except AddressValueError:
            # IPv6 or invalid IP
            return False

    def _cache_location(self, ip_address: str, location: Dict[str, Optional[str]]):
        """缓存地理位置信息"""
        try:
            # 简单的LRU缓存策略
            if len(self.cache) >= self.max_cache_size:
                # 移除最旧的条目
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
            
            self.cache[ip_address] = location
            
        except Exception as e:
            logger.error(f"缓存地理位置信息出错: {str(e)}")

    def _default_location(self, is_private: bool = False) -> Dict[str, Optional[str]]:
        """返回默认地理位置信息"""
        if is_private:
            return {
                'country': 'Local',
                'region': 'Private Network',
                'city': 'Private Network',
                'latitude': None,
                'longitude': None,
                'timezone': None,
                'isp': 'Private Network'
            }
        else:
            return {
                'country': None,
                'region': None,
                'city': None,
                'latitude': None,
                'longitude': None,
                'timezone': None,
                'isp': None
            }

    async def get_batch_locations(self, ip_addresses: list[str]) -> Dict[str, Dict[str, Optional[str]]]:
        """批量获取IP地址的地理位置信息"""
        try:
            results = {}
            
            # 并发请求以提高效率
            tasks = []
            for ip in ip_addresses:
                if ip:
                    tasks.append(self._get_location_with_ip(ip))
            
            # 限制并发数量以避免API限制
            semaphore = asyncio.Semaphore(10)
            
            async def limited_get_location(ip):
                async with semaphore:
                    location = await self.get_location(ip)
                    return ip, location
            
            # 执行所有任务
            task_results = await asyncio.gather(
                *[limited_get_location(ip) for ip in ip_addresses if ip],
                return_exceptions=True
            )
            
            # 处理结果
            for result in task_results:
                if isinstance(result, tuple):
                    ip, location = result
                    results[ip] = location
                elif isinstance(result, Exception):
                    logger.error(f"批量获取地理位置出错: {str(result)}")
            
            return results
            
        except Exception as e:
            logger.error(f"批量获取地理位置信息出错: {str(e)}")
            return {}

    async def _get_location_with_ip(self, ip_address: str) -> tuple[str, Dict[str, Optional[str]]]:
        """获取地理位置信息并返回IP地址"""
        location = await self.get_location(ip_address)
        return ip_address, location

    async def analyze_geographic_distribution(self, locations: list[Dict[str, Optional[str]]]) -> Dict[str, any]:
        """分析地理分布"""
        try:
            analysis = {
                'total_locations': len(locations),
                'countries': {},
                'regions': {},
                'cities': {},
                'unique_countries': 0,
                'unique_regions': 0,
                'unique_cities': 0,
                'top_countries': [],
                'top_regions': [],
                'top_cities': []
            }
            
            for location in locations:
                country = location.get('country')
                region = location.get('region')
                city = location.get('city')
                
                # 统计国家
                if country:
                    analysis['countries'][country] = analysis['countries'].get(country, 0) + 1
                
                # 统计地区
                if region:
                    analysis['regions'][region] = analysis['regions'].get(region, 0) + 1
                
                # 统计城市
                if city:
                    analysis['cities'][city] = analysis['cities'].get(city, 0) + 1
            
            # 计算唯一数量
            analysis['unique_countries'] = len(analysis['countries'])
            analysis['unique_regions'] = len(analysis['regions'])
            analysis['unique_cities'] = len(analysis['cities'])
            
            # 获取排名前列的地区
            analysis['top_countries'] = sorted(
                analysis['countries'].items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:10]
            
            analysis['top_regions'] = sorted(
                analysis['regions'].items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:10]
            
            analysis['top_cities'] = sorted(
                analysis['cities'].items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:10]
            
            return analysis
            
        except Exception as e:
            logger.error(f"分析地理分布出错: {str(e)}")
            return {
                'total_locations': 0,
                'countries': {},
                'regions': {},
                'cities': {},
                'unique_countries': 0,
                'unique_regions': 0,
                'unique_cities': 0,
                'top_countries': [],
                'top_regions': [],
                'top_cities': [],
                'error': str(e)
            }

    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()
        logger.info("地理位置缓存已清空")

    def get_cache_stats(self) -> Dict[str, int]:
        """获取缓存统计信息"""
        return {
            'cache_size': len(self.cache),
            'max_cache_size': self.max_cache_size
        }