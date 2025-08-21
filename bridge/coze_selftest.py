#!/usr/bin/env python3
"""
Coze 自检脚本
运行：python -m bridge.coze_selftest
"""
import sys
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """主函数：执行 Coze 自检"""
    try:
        # 导入 coze_client 模块
        from .coze_client import selftest
        
        # 执行自检
        result = selftest()
        
        # 输出成功结果
        preview = result[:60] + "..." if len(result) > 60 else result
        print(f"Coze OK: {preview}")
        
        # 正常退出
        sys.exit(0)
        
    except ImportError as e:
        logger.error(f"❌ 模块导入失败: {e}")
        print("❌ 模块导入失败，请检查项目结构")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Coze 自检失败: {e}")
        print(f"❌ Coze 自检失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
