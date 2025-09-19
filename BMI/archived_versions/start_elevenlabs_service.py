#!/usr/bin/env python3
"""
北冥智学 - ElevenLabs服务启动脚本
自动验证配置并启动WebSocket服务器
"""

import os
import sys
import asyncio
import subprocess
from pathlib import Path
from elevenlabs_health_check import ElevenLabsHealthChecker


def load_env_file(env_file: str = ".env.elevenlabs"):
    """加载环境变量文件"""
    env_path = Path(env_file)
    
    if env_path.exists():
        print(f"📋 加载配置文件: {env_file}")
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()
        return True
    else:
        print(f"⚠️ 配置文件不存在: {env_file}")
        return False


def check_dependencies():
    """检查必需的依赖"""
    required_packages = [
        "fastapi",
        "uvicorn",
        "aiohttp",
        "speechrecognition",
        "pydub",
        "websockets"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ 缺少必需的依赖包:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n请运行以下命令安装:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    print("✅ 所有依赖包已安装")
    return True


async def validate_configuration():
    """验证配置"""
    print("🔧 验证ElevenLabs配置...")
    
    checker = ElevenLabsHealthChecker()
    result = await checker.run_full_health_check()
    
    if result["overall_status"] == "healthy":
        print("✅ 配置验证通过!")
        return True
    else:
        print("❌ 配置验证失败:")
        for check_name, check_result in result["details"].items():
            if check_result.get("status") == "error":
                print(f"   - {check_name}: {check_result.get('error', 'Unknown error')}")
        return False


def start_websocket_server():
    """启动WebSocket服务器"""
    print("🚀 启动ElevenLabs WebSocket服务器...")
    
    try:
        # 启动服务器
        subprocess.run([
            sys.executable, 
            "elevenlabs_websocket_server.py"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ 服务器启动失败: {e}")
        return False
    except KeyboardInterrupt:
        print("\n⏹️ 服务器被用户停止")
        return True


async def main():
    """主函数"""
    print("🎯 北冥智学 - ElevenLabs语音服务启动程序")
    print("="*50)
    
    # 1. 加载环境变量
    if not load_env_file():
        print("💡 提示: 您可以创建 .env.elevenlabs 文件来配置API密钥")
        print("   格式: ELEVENLABS_API_KEY=your_api_key_here")
    
    # 2. 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 3. 验证配置
    config_valid = await validate_configuration()
    
    if not config_valid:
        print("\n🔧 配置问题修复建议:")
        if not os.getenv("ELEVENLABS_API_KEY"):
            print("   1. 获取API密钥: https://elevenlabs.io/app/developers/api-keys")
            print("   2. 设置环境变量: export ELEVENLABS_API_KEY=your_key")
            print("   3. 或创建 .env.elevenlabs 文件")
        print("\n⚠️ 由于配置问题，某些功能可能不可用")
        
        response = input("\n是否仍要启动服务器? (y/n): ").lower().strip()
        if response != 'y':
            print("👋 启动取消")
            sys.exit(1)
    
    # 4. 启动服务器
    print("\n🌟 配置验证完成，启动服务器...")
    print("📍 服务地址: http://localhost:8008")
    print("🧪 测试页面: http://localhost:8008/test")
    print("🎤 WebSocket: ws://localhost:8008/ws/{client_id}")
    print("\n按 Ctrl+C 停止服务器\n")
    
    start_websocket_server()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 程序已退出")
    except Exception as e:
        print(f"❌ 程序异常: {e}")
        sys.exit(1)