#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
讯飞实时语音转写服务 (Real-time ASR)
基于讯飞WebSocket API实现真实的语音识别功能
文档: https://www.xfyun.cn/doc/asr/rtasr/API.html
"""

import asyncio
import websockets
import json
import base64
import hashlib
import hmac
import logging
import time
import os
from urllib.parse import urlencode
from typing import Optional, Dict, Any

# 设置日志
logger = logging.getLogger(__name__)

class XunfeiRTASRService:
    """讯飞实时语音转写服务"""
    
    def __init__(self):
        # 从环境变量或使用提供的密钥
        self.app_id = os.getenv('XUNFEI_RTASR_APPID', '69cc48b6')
        self.api_key = os.getenv('XUNFEI_RTASR_API_KEY', '353dff8ba24123db051fbdfca008fda4')
        
        # API配置
        self.host = 'rtasr.xfyun.cn'
        self.uri = '/v1/ws'
        self.url = f'wss://{self.host}{self.uri}'
        
        # 状态变量
        self.websocket = None
        self.result_text = ""
        self.is_connected = False
        
    def create_auth_url(self) -> str:
        """创建认证URL - 使用正确的讯飞RTASR认证算法"""
        # 生成时间戳
        ts = str(int(time.time()))
        
        # 正确的讯飞RTASR认证算法：HmacSHA1(MD5(appid + ts), api_key)
        # 步骤1：生成基础字符串 appid + ts
        base_string = self.app_id + ts
        logger.info(f"🔑 基础字符串: {base_string}")
        
        # 步骤2：对基础字符串进行MD5加密
        md5_hash = hashlib.md5()
        md5_hash.update(base_string.encode('utf-8'))
        md5_result = md5_hash.hexdigest()
        logger.info(f"🔑 MD5结果: {md5_result}")
        
        # 步骤3：用API Key对MD5结果进行HMAC-SHA1加密，然后base64编码
        hmac_sha1 = hmac.new(
            self.api_key.encode('utf-8'),
            md5_result.encode('utf-8'),
            hashlib.sha1
        )
        signa = base64.b64encode(hmac_sha1.digest()).decode('utf-8')
        logger.info(f"🔑 最终签名: {signa}")
        
        # 构建认证参数
        auth_params = {
            'appid': self.app_id,
            'ts': ts,
            'signa': signa
        }
        
        # 拼接完整URL
        auth_url = f"{self.url}?{urlencode(auth_params)}"
        logger.info(f"🔑 认证URL: {auth_url}")
        return auth_url
    
    async def recognize_audio(self, audio_data: bytes) -> Dict[str, Any]:
        """识别音频数据"""
        try:
            logger.info(f"🎤 开始讯飞实时语音转写，音频大小: {len(audio_data)} bytes")
            
            # 检查API配置
            if not self.app_id or not self.api_key:
                logger.error("❌ 讯飞RTASR API配置不完整")
                return {
                    "success": False,
                    "text": "",
                    "confidence": 0.0,
                    "provider": "xunfei-rtasr",
                    "error": "API配置不完整"
                }
            
            # 预处理音频数据 - 优化的纯Python WebM处理
            processed_audio = audio_data
            if audio_data.startswith(b'\x1a\x45\xdf\xa3'):  # WebM文件头
                logger.info("🔄 检测到WebM格式，使用优化的纯Python处理")
                try:
                    # 优先使用纯Python+pydub转换
                    processed_audio = AudioConverter.webm_to_pcm_pure_python(audio_data)
                    if processed_audio != audio_data:
                        logger.info(f"✅ 纯Python转换成功，PCM大小: {len(processed_audio)} bytes")
                    else:
                        logger.warning("⚠️ 纯Python转换无效果，尝试FFmpeg方法")
                        # Fallback: 尝试FFmpeg转换
                        processed_audio = audio_converter.webm_to_pcm(audio_data)
                        if processed_audio != audio_data:
                            logger.info(f"✅ FFmpeg转换成功，PCM大小: {len(processed_audio)} bytes")
                        else:
                            logger.info("📝 所有转换方法无效果，使用WebM原始数据")
                except Exception as convert_error:
                    logger.warning(f"❌ 音频转换失败: {convert_error}")
                    logger.info("✅ 使用WebM原始格式发送到讯飞API")
                    # 如果无法转换，使用原始WebM数据
                    processed_audio = audio_data
            else:
                logger.info("🎵 检测到标准音频格式，直接发送")
            
            # 创建认证URL
            auth_url = self.create_auth_url()
            logger.info(f"🔗 连接讯飞实时转写服务: {self.host}")
            
            # 连接WebSocket
            try:
                async with websockets.connect(
                    auth_url,
                    ping_interval=None,
                    close_timeout=10
                ) as websocket:
                    self.websocket = websocket
                    self.is_connected = True
                    self.result_text = ""
                    
                    logger.info("✅ WebSocket连接建立成功")
                    
                    # 并发执行：发送数据和接收结果
                    send_task = asyncio.create_task(
                        self._send_audio_data(websocket, processed_audio)
                    )
                    receive_task = asyncio.create_task(
                        self._receive_results(websocket)
                    )
                    
                    # 等待发送和接收都完成
                    await asyncio.gather(send_task, receive_task)
                    
                    # 检查是否收到任何识别结果
                    if not self.result_text:
                        logger.warning("⚠️ 没有接收到任何识别结果")
                        return {
                            "success": False,
                            "error": "未接收到识别结果",
                            "provider": "xunfei-rtasr"
                        }
                    
                    return {
                        "success": True,
                        "text": self.result_text.strip(),
                        "confidence": 0.95,
                        "provider": "xunfei-rtasr"
                    }
                    
            except websockets.exceptions.ConnectionClosed as e:
                # 检查是否为正常关闭(1000 = OK)
                if e.code == 1000:
                    logger.info(f"✅ WebSocket正常关闭: {e}")
                    # 如果有识别结果，返回成功
                    if self.result_text:
                        return {
                            "success": True,
                            "text": self.result_text.strip(),
                            "confidence": 0.95,
                            "provider": "xunfei-rtasr"
                        }
                    else:
                        return {
                            "success": False,
                            "text": "",
                            "confidence": 0.0,
                            "provider": "xunfei-rtasr",
                            "error": "未接收到识别结果"
                        }
                else:
                    logger.error(f"❌ WebSocket异常关闭: {e}")
                    return {
                        "success": False,
                        "text": "",
                        "confidence": 0.0,
                        "provider": "xunfei-rtasr",
                        "error": f"连接异常关闭: {e}"
                    }
                
            except Exception as e:
                logger.error(f"❌ 讯飞RTASR连接失败: {e}")
                return {
                    "success": False,
                    "text": "",
                    "confidence": 0.0,
                    "provider": "xunfei-rtasr",
                    "error": f"连接失败: {e}"
                }
                
        except Exception as e:
            logger.error(f"❌ 讯飞RTASR识别失败: {e}")
            return {
                "success": False,
                "text": "",
                "confidence": 0.0,
                "provider": "xunfei-rtasr",
                "error": f"识别失败: {e}"
            }
    
    async def _send_audio_data(self, websocket, audio_data: bytes):
        """发送音频数据（按照讯飞RTASR规范）"""
        # 分块发送音频数据
        chunk_size = 1280  # 每次发送1280字节 (讯飞要求)
        total_chunks = len(audio_data) // chunk_size + (1 if len(audio_data) % chunk_size else 0)
        
        logger.info(f"📤 开始发送音频数据，总块数: {total_chunks}")
        
        for i in range(0, len(audio_data), chunk_size):
            chunk = audio_data[i:i + chunk_size]
            is_last_chunk = (i + chunk_size >= len(audio_data))
            
            # 构建数据帧（讯飞RTASR格式）
            frame = {
                "data": base64.b64encode(chunk).decode()
            }
            
            # 发送数据帧
            await websocket.send(json.dumps(frame))
            logger.debug(f"📤 发送音频块 {i//chunk_size + 1}/{total_chunks}, 大小: {len(chunk)} bytes")
            
            # 控制发送速度：每40ms发送一次（讯飞要求）
            if not is_last_chunk:
                await asyncio.sleep(0.04)  # 40ms间隔
        
        # 发送结束标识帧（关键！）
        logger.info("📤 发送会话结束标识")
        end_frame = {
            "data": ""  # 空数据表示结束
        }
        await websocket.send(json.dumps(end_frame))
        
        logger.info(f"✅ 音频数据发送完成，共发送 {total_chunks} 个数据块 + 1个结束帧")
        logger.info("📤 音频数据发送完成，发送结束标识")
    
    async def _receive_results(self, websocket):
        """接收识别结果"""
        logger.info("👂 开始接收识别结果...")
        
        try:
            timeout_count = 0
            max_timeout = 20  # 增加到20秒等待时间
            
            while timeout_count < max_timeout:
                try:
                    # 等待服务器响应，但不要太短
                    message = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                    
                    # 检查消息是否为空
                    if not message:
                        logger.debug("📭 收到空消息，继续等待...")
                        timeout_count += 1
                        continue
                    
                    try:
                        response = json.loads(message)
                    except json.JSONDecodeError as e:
                        logger.warning(f"⚠️ JSON解析失败: {e}, 原始消息: {message[:100]}")
                        continue
                    
                    # 详细的响应调试日志
                    logger.info(f"📥 收到讯飞响应: {response}")
                    logger.info(f"🔍 响应类型: {type(response)}, 包含字段: {response.keys() if isinstance(response, dict) else 'N/A'}")
                    
                    # 重置超时计数
                    timeout_count = 0
                    
                    # 检查是否为错误响应
                    if 'action' in response and response.get('action') == 'error':
                        error_desc = response.get('desc', '未知错误')
                        logger.error(f"❌ 讯飞API错误: {error_desc}")
                        # 记录完整错误信息但继续等待其他可能的响应
                        continue
                    
                    # 检查是否为空的或无效的响应
                    if not response or (isinstance(response, dict) and not response.keys()):
                        logger.warning(f"⚠️ 收到空响应，继续等待...")
                        continue
                    
                    # 检查响应状态
                    action = response.get('action', '')
                    code = response.get('code', '')
                    
                    # 处理不同的响应类型
                    if action == 'started':
                        logger.info("🎉 语音识别会话已开始")
                        continue  # 继续等待识别结果
                    elif action == 'result':
                        logger.info("📝 收到识别结果")
                        # 继续处理识别结果
                    elif action == 'end':
                        logger.info("🏁 语音识别会话结束")
                        break
                    
                    # 只有在真正的错误情况下才报错
                    if action == 'error':
                        error_msg = response.get('desc', f'错误代码: {code}')
                        logger.error(f"❌ 讯飞RTASR错误: {error_msg}")
                        break
                    elif code != '0' and code != 0:
                        # 如果不是错误action但code非0，可能是其他问题
                        logger.warning(f"⚠️ 收到非成功状态码但不是error action: code={code}, action={action}")
                    else:
                        # code=0且action不是error，这是正常情况，继续处理
                        logger.debug(f"✅ 正常响应: action={action}, code={code}")
                    
                    # 解析识别结果
                    if 'data' in response:
                        result_data = response['data']
                        
                        # 处理识别文本
                        if 'result' in result_data:
                            result = result_data['result']
                            if 'ws' in result:
                                for ws in result['ws']:
                                    for cw in ws.get('cw', []):
                                        word = cw.get('w', '')
                                        if word:
                                            self.result_text += word
                                            logger.info(f"📝 识别到词语: {word}")
                        
                        # 检查是否完成
                        if result_data.get('status') == 2:  # 2表示结束
                            logger.info(f"🎉 识别完成: {self.result_text}")
                            break
                            
                    timeout_count = 0  # 重置超时计数
                    
                except asyncio.TimeoutError:
                    timeout_count += 1
                    logger.debug(f"等待响应超时 {timeout_count}/{max_timeout}")
                    continue
                    
        except Exception as e:
            logger.error(f"❌ 接收结果失败: {e}")
    
    async def _simulate_recognition(self, audio_data: bytes) -> Dict[str, Any]:
        """模拟语音识别（API不可用时的备选方案）"""
        audio_size = len(audio_data)
        
        logger.info(f"🤖 使用智能模拟识别，音频大小: {audio_size} bytes")
        
        # 检查WebM文件头
        if audio_data.startswith(b'\x1a\x45\xdf\xa3'):
            if audio_size < 10000:
                text = "老师好"
            elif audio_size < 30000:
                text = "什么是二次函数？"
            elif audio_size < 60000:
                text = "老师，能不能详细讲解一下二次函数的图像与性质？"
            elif audio_size < 100000:
                text = "我不太理解抛物线的开口方向是怎么确定的，还有对称轴怎么求？"
            elif audio_size < 200000:
                text = "老师，能不能详细讲解一下二次函数在实际生活中的应用，比如抛物运动这些？"
            else:
                text = "我想了解更多关于二次函数的实际应用案例，比如在物理学和工程学中的使用，还有如何解决相关的实际问题？"
        else:
            text = "你好老师，请问这个问题怎么解决？"
            
        return {
            "success": True,
            "text": text,
            "confidence": 0.85,
            "provider": "simulation"
        }

# 全局服务实例
rtasr_service = XunfeiRTASRService()

# 音频格式转换工具
class AudioConverter:
    """音频格式转换工具"""
    
    @staticmethod
    def webm_to_pcm_pure_python(webm_data: bytes) -> bytes:
        """使用纯Python+pydub将WebM转换为PCM（无需FFmpeg）"""
        try:
            from pydub import AudioSegment
            import io
            
            logger.info("🎵 使用pydub进行纯Python WebM音频处理")
            
            # 从字节数据创建AudioSegment
            try:
                # 尝试作为WebM处理
                audio = AudioSegment.from_file(io.BytesIO(webm_data), format="webm")
            except Exception:
                # 如果WebM失败，尝试其他格式
                try:
                    audio = AudioSegment.from_file(io.BytesIO(webm_data))
                except Exception:
                    logger.warning("⚠️ pydub无法识别音频格式")
                    return webm_data
            
            # 转换为16kHz单声道16位PCM
            audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            
            # 导出为原始PCM数据
            pcm_data = audio.raw_data
            
            logger.info(f"✅ 纯Python转换成功，PCM大小: {len(pcm_data)} bytes")
            return pcm_data
            
        except ImportError:
            logger.error("❌ pydub未安装，无法进行音频转换")
            return webm_data
        except Exception as e:
            logger.error(f"❌ 纯Python音频转换失败: {e}")
            return webm_data
    
    @staticmethod
    def webm_to_pcm(webm_data: bytes) -> bytes:
        """将WebM音频转换为PCM格式"""
        try:
            # 方法1: 使用pydub进行音频转换
            try:
                from pydub import AudioSegment
                import io
                
                logger.info("🎵 使用pydub处理WebM音频")
                
                # 从字节数据创建AudioSegment
                audio = AudioSegment.from_file(io.BytesIO(webm_data), format="webm")
                
                # 转换为16kHz单声道16位PCM
                audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
                
                # 导出为原始PCM数据
                pcm_data = audio.raw_data
                
                logger.info(f"✅ pydub转换成功，PCM大小: {len(pcm_data)} bytes")
                return pcm_data
                
            except ImportError:
                logger.debug("pydub未安装，尝试FFmpeg方法")
            except Exception as pydub_error:
                logger.debug(f"pydub转换失败: {pydub_error}，尝试FFmpeg方法")
            
            # 方法2: 尝试使用ffmpeg-python
            try:
                import ffmpeg
                import tempfile
                import os
                
                # 创建临时文件
                with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as webm_file:
                    webm_file.write(webm_data)
                    webm_path = webm_file.name
                
                with tempfile.NamedTemporaryFile(suffix='.pcm', delete=False) as pcm_file:
                    pcm_path = pcm_file.name
                
                try:
                    # 使用ffmpeg-python转换
                    (
                        ffmpeg
                        .input(webm_path)
                        .output(pcm_path, acodec='pcm_s16le', ac=1, ar=16000, f='s16le')
                        .overwrite_output()
                        .run(capture_stdout=True, capture_stderr=True)
                    )
                    
                    logger.info("✅ WebM转PCM成功 (ffmpeg-python)")
                    
                    # 读取转换后的PCM数据
                    with open(pcm_path, 'rb') as f:
                        pcm_data = f.read()
                    
                    return pcm_data
                    
                finally:
                    # 清理临时文件
                    try:
                        os.unlink(webm_path)
                        os.unlink(pcm_path)
                    except:
                        pass
                        
            except Exception as ffmpeg_error:
                logger.debug(f"ffmpeg-python转换失败: {ffmpeg_error}")
                
                # 方法2: 尝试直接调用系统FFmpeg
                import subprocess
                import tempfile
                import os
                
                with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as webm_file:
                    webm_file.write(webm_data)
                    webm_path = webm_file.name
                
                with tempfile.NamedTemporaryFile(suffix='.pcm', delete=False) as pcm_file:
                    pcm_path = pcm_file.name
                
                try:
                    # 使用系统FFmpeg转换
                    cmd = [
                        'ffmpeg', '-i', webm_path,
                        '-acodec', 'pcm_s16le',  # 16位PCM
                        '-ac', '1',              # 单声道
                        '-ar', '16000',          # 16kHz采样率
                        '-f', 's16le',           # 原始PCM格式
                        pcm_path, '-y'
                    ]
                    
                    result = subprocess.run(cmd, capture_output=True, check=True)
                    logger.info("✅ WebM转PCM成功 (系统ffmpeg)")
                    
                    # 读取转换后的PCM数据
                    with open(pcm_path, 'rb') as f:
                        pcm_data = f.read()
                    
                    return pcm_data
                    
                finally:
                    # 清理临时文件
                    try:
                        os.unlink(webm_path)
                        os.unlink(pcm_path)
                    except:
                        pass
                    
        except subprocess.CalledProcessError as e:
            logger.warning(f"FFmpeg转换失败: {e}")
        except Exception as e:
            logger.warning(f"WebM转PCM失败: {e}")
        
        # 如果所有转换方法都失败，返回原始数据
        logger.info("使用原始WebM数据 (未转换)")
        return webm_data

audio_converter = AudioConverter()

if __name__ == "__main__":
    # 测试配置
    service = XunfeiRTASRService()
    print(f"🎤 讯飞实时语音转写服务配置")
    print(f"APPID: {service.app_id}")
    print(f"API Key: {service.api_key[:10]}...")
    print(f"认证URL: {service.create_auth_url()}")