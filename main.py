"""
主程序 - 程序入口
作用：整合所有模块，提供命令行交互界面
"""
import sys
import os

from config import config
from client import DeepSeekClient
from errors import APIError
from session import session_manager
from export import exporter

def clear_screen():
    """清屏"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_help():
    """打印帮助信息"""
    print("\n" + "-" * 50)
    print("命令说明:")
    print("  /help      - 显示帮助")
    print("  /clear     - 清屏")
    print("  /new       - 新会话")
    print("  /stats     - 显示统计")
    print("  /export    - 导出对话数据")
    print("  /quit      - 退出")
    print("-" * 50)


def print_stats(session):
    """打印统计信息"""
    stats = session.get_stats()
    print(f"\n会话统计:")
    print(f"  提问次数: {stats['question_count']}")
    print(f"  Token消耗: {stats['total_tokens']}")
    print(f"  会话时长: {stats['duration_minutes']:.1f} 分钟")


def main():
    """主函数"""
    clear_screen()

    # 检查API密钥
    if not config.api.api_key:
        print("错误: 未设置API密钥")
        print("请设置环境变量 DEEPSEEK_API_KEY")
        print("或在 config.py 中直接设置")
        return

    client = DeepSeekClient()
    session = session_manager.get_current()

    print("=" * 50)
    print("DeepSeek 智能助手")
    print("输入 /help 查看命令")
    print("=" * 50)

    while True:
        try:
            user_input = input("\n> ").strip()

            if not user_input:
                continue

            # 处理命令
            if user_input in ['/quit', '/exit']:
                stats = session.get_stats()
                print(f"\n共提问 {stats['question_count']} 个问题")
                print(f"总消耗 {stats['total_tokens']} tokens")
                print("再见")
                break

            elif user_input == '/help':
                print_help()
                continue

            elif user_input == '/clear':
                clear_screen()
                print("屏幕已清空")
                continue

            elif user_input == '/new':
                session = session_manager.create_new()
                print("新会话已创建")
                continue

            elif user_input == '/stats':
                print_stats(session)
                continue

            elif user_input == '/export':
                exporter.export_current()
                continue

            # 正常问答
            print("", end="", flush=True)

            full_content = ""
            usage = None

            for result in client.chat_stream(user_input, session.get_history()):
                if isinstance(result, APIError):
                    print(f"\n错误: {result.user_message()}")
                    full_content = None
                    break
                elif isinstance(result, dict):
                    usage = result
                else:
                    print(result, end="", flush=True)
                    full_content += result

            if full_content:
                session.add_turn(user_input, full_content, usage or {})
                print()
                if config.show_usage and usage:
                    print(
                        f"\n[token] in:{usage.get('prompt_tokens', 0)} out:{usage.get('completion_tokens', 0)} total:{usage.get('total_tokens', 0)}")

        except KeyboardInterrupt:
            print("\n\n中断，再见")
            break
        except Exception as e:
            print(f"\n错误: {e}")
            continue

    client.close()


if __name__ == "__main__":
    main()