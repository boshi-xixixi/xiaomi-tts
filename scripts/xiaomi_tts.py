#!/usr/bin/env python3
"""
Xiaomi MiMo TTS - 小米语音合成工具

支持 MiMo-V2.5-TTS 系列模型的语音合成：
- mimo-v2.5-tts: 预置音色
- mimo-v2.5-tts-voicedesign: 文本设计音色
- mimo-v2.5-tts-voiceclone: 音频克隆音色

API Key 配置优先级:
    1. 环境变量 MIMO_API_KEY
    2. .env 文件中的 MIMO_API_KEY
    3. 交互式提示输入

用法:
    python xiaomi_tts.py --text "你好世界" --output audio.wav
    python xiaomi_tts.py --text "你好世界" --output audio.wav --voice "冰糖"
    python xiaomi_tts.py --text "歌词内容" --output song.wav --singing
    python xiaomi_tts.py --model mimo-v2.5-tts-voicedesign --voice-description "温暖的女声" --text "你好" --output audio.wav
"""

import os
import sys
import argparse
import base64
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("错误: 请先安装 openai 库")
    print("运行: pip install openai")
    sys.exit(1)


PRESET_VOICES = {
    "冰糖": {"language": "中文", "gender": "女性"},
    "茉莉": {"language": "中文", "gender": "女性"},
    "苏打": {"language": "中文", "gender": "男性"},
    "白桦": {"language": "中文", "gender": "男性"},
    "Mia": {"language": "英文", "gender": "女性"},
    "Chloe": {"language": "英文", "gender": "女性"},
    "Milo": {"language": "英文", "gender": "男性"},
    "Dean": {"language": "英文", "gender": "男性"},
}

MODELS = {
    "tts": "mimo-v2.5-tts",
    "voicedesign": "mimo-v2.5-tts-voicedesign",
    "voiceclone": "mimo-v2.5-tts-voiceclone",
}

API_BASE_URL = "https://api.xiaomimimo.com/v1"


def load_env_file(env_path=None):
    """从 .env 文件加载环境变量"""
    if env_path is None:
        script_dir = Path(__file__).parent.parent
        env_path = script_dir / ".env"

    if not env_path.exists():
        return None

    env_vars = {}
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                if "=" in line:
                    key, value = line.split("=", 1)
                    env_vars[key.strip()] = value.strip()

    return env_vars


def get_api_key():
    """
    获取 API Key，优先级:
    1. 环境变量
    2. .env 文件
    3. 交互式输入
    """
    api_key = os.environ.get("MIMO_API_KEY")
    if api_key:
        return api_key

    env_vars = load_env_file()
    if env_vars and "MIMO_API_KEY" in env_vars:
        return env_vars["MIMO_API_KEY"]

    print("=" * 50)
    print("未检测到 MIMO_API_KEY")
    print("=" * 50)
    print()
    print("请选择配置方式:")
    print()
    print("方式 1: 直接输入 API Key (本次有效)")
    print("方式 2: 创建 .env 配置文件 (永久有效)")
    print()

    choice = input("请输入选项 (1/2, 默认 1): ").strip()

    if choice == "2":
        script_dir = Path(__file__).parent.parent
        env_file = script_dir / ".env"

        if env_file.exists():
            print(f"\n检测到已存在 .env 文件: {env_file}")
            overwrite = input("是否覆盖? (y/N): ").strip().lower()
            if overwrite != "y":
                print("请在 .env 文件中手动填写 MIMO_API_KEY")
                sys.exit(1)

        api_key = input("\n请输入你的 MIMO_API_KEY: ").strip()
        if not api_key:
            print("错误: API Key 不能为空")
            sys.exit(1)

        with open(env_file, "w", encoding="utf-8") as f:
            f.write(f"MIMO_API_KEY={api_key}\n")

        print(f"\n已成功创建配置文件: {env_file}")
        print("下次运行将自动使用此配置")
        return api_key
    else:
        api_key = input("\n请输入你的 MIMO_API_KEY: ").strip()
        if not api_key:
            print("错误: API Key 不能为空")
            sys.exit(1)
        print("\n提示: 如需永久保存，请创建 .env 文件或设置环境变量")
        return api_key


def create_client():
    api_key = get_api_key()
    return OpenAI(api_key=api_key, base_url=API_BASE_URL)


def build_style_tag(styles):
    if not styles:
        return ""
    if isinstance(styles, str):
        styles = [styles]
    return f"({' '.join(styles)})"


def build_text_with_tags(text, styles=None, audio_tags=None):
    prefix = build_style_tag(styles) if styles else ""
    if audio_tags:
        if isinstance(audio_tags, str):
            audio_tags = [audio_tags]
        for tag in audio_tags:
            text = text.replace(tag, f"[{tag}]")
    return prefix + text


def synthesize(
    text,
    output_path,
    model="tts",
    voice=None,
    voice_description=None,
    styles=None,
    audio_tags=None,
    user_instruction=None,
    audio_format="wav",
    stream=False,
    optimize_text_preview=False,
):
    client = create_client()

    if model not in MODELS:
        print(f"错误: 不支持的模型 {model}")
        print(f"支持的模型: {', '.join(MODELS.keys())}")
        sys.exit(1)

    model_id = MODELS[model]

    if model == "tts" and not voice:
        voice = "mimo_default"

    if voice and voice in PRESET_VOICES:
        voice_id = voice
    elif voice:
        voice_id = voice
    else:
        voice_id = None

    assistant_content = build_text_with_tags(text, styles, audio_tags)

    messages = []

    if model == "voicedesign":
        if not voice_description:
            print("错误: voicedesign 模型需要提供 voice_description")
            sys.exit(1)
        messages.append({"role": "user", "content": voice_description})
        if not optimize_text_preview:
            messages.append({"role": "assistant", "content": assistant_content})
    else:
        if user_instruction:
            messages.append({"role": "user", "content": user_instruction})
        messages.append({"role": "assistant", "content": assistant_content})

    audio_params = {"format": audio_format}
    if voice_id:
        audio_params["voice"] = voice_id
    if optimize_text_preview:
        audio_params["optimize_text_preview"] = True

    print(f"正在合成音频...")
    print(f"模型: {model_id}")
    if voice_id:
        print(f"音色: {voice_id}")
    if styles:
        print(f"风格: {', '.join(styles) if isinstance(styles, list) else styles}")

    try:
        completion = client.chat.completions.create(
            model=model_id,
            messages=messages,
            audio=audio_params,
            stream=stream,
        )

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if stream:
            import numpy as np
            import soundfile as sf

            collected_chunks = np.array([], dtype=np.float32)
            chunk_count = 0

            for chunk in completion:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                audio = getattr(delta, "audio", None)

                if audio is not None:
                    pcm_bytes = base64.b64decode(audio["data"])
                    np_pcm = (
                        np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32)
                        / 32768.0
                    )
                    collected_chunks = np.concatenate((collected_chunks, np_pcm))
                    chunk_count += 1
                    print(f"已接收 {chunk_count} 个音频块", end="\r")

            print(f"\n正在保存到 {output_path}...")
            sf.write(str(output_path), collected_chunks, samplerate=24000)
        else:
            message = completion.choices[0].message
            audio_bytes = base64.b64decode(message.audio.data)

            print(f"正在保存到 {output_path}...")
            with open(output_path, "wb") as f:
                f.write(audio_bytes)

        print(f"音频已保存到: {output_path}")
        return str(output_path)

    except Exception as e:
        print(f"错误: 合成失败 - {e}")
        sys.exit(1)


def list_voices():
    print("预置音色列表:")
    print("-" * 40)
    for name, info in PRESET_VOICES.items():
        print(f"  {name:8} | {info['language']:4} | {info['gender']}")
    print("-" * 40)
    print("默认音色: mimo_default")


def main():
    parser = argparse.ArgumentParser(
        description="小米 MiMo 语音合成工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用预置音色合成
  python xiaomi_tts.py -t "你好世界" -o output.wav
  python xiaomi_tts.py -t "你好世界" -o output.wav -v "冰糖"

  # 使用风格标签
  python xiaomi_tts.py -t "开心)今天天气真好" -o output.wav -v "冰糖"
  python xiaomi_tts.py -t "你好" -o output.wav -v "冰糖" -s "开心" "活泼"

  # 唱歌模式 (仅 mimo-v2.5-tts 支持)
  python xiaomi_tts.py -t "原谅我这一生不羁放纵爱自由" -o song.wav --singing

  # 使用文本设计音色
  python xiaomi_tts.py --model voicedesign -vd "温暖的中年女性声音" -t "你好" -o output.wav

  # 使用自然语言指令控制风格
  python xiaomi_tts.py -t "你好" -o output.wav -u "用轻快上扬的语调，语速稍快"

  # 流式调用
  python xiaomi_tts.py -t "你好" -o output.wav --stream

  # 列出所有预置音色
  python xiaomi_tts.py --list-voices
        """,
    )

    parser.add_argument("-t", "--text", help="要合成的文本内容")
    parser.add_argument("-o", "--output", help="输出音频文件路径", default="output.wav")
    parser.add_argument(
        "-m",
        "--model",
        choices=["tts", "voicedesign", "voiceclone"],
        default="tts",
        help="选择模型 (默认: tts)",
    )
    parser.add_argument("-v", "--voice", help="预置音色名称")
    parser.add_argument(
        "-vd", "--voice-description", help="音色描述 (仅 voicedesign 模型需要)"
    )
    parser.add_argument(
        "-s", "--styles", nargs="*", help="风格标签 (如: 开心 活泼 温柔)"
    )
    parser.add_argument(
        "-at", "--audio-tags", nargs="*", help="音频标签 (如: 深呼吸 叹气 轻笑)"
    )
    parser.add_argument(
        "-u", "--user-instruction", help="自然语言风格指令 (放在 user message 中)"
    )
    parser.add_argument(
        "--audio-format",
        choices=["wav", "pcm16"],
        default="wav",
        help="音频格式 (默认: wav)",
    )
    parser.add_argument(
        "--stream", action="store_true", help="使用流式调用"
    )
    parser.add_argument(
        "--singing", action="store_true", help="启用唱歌模式 (自动添加 (唱歌) 标签)"
    )
    parser.add_argument(
        "--optimize-text",
        action="store_true",
        help="智能润色目标文本 (仅 voicedesign 模型)",
    )
    parser.add_argument("--list-voices", action="store_true", help="列出所有预置音色")
    parser.add_argument(
        "--setup",
        action="store_true",
        help="配置 API Key (创建 .env 文件)",
    )

    args = parser.parse_args()

    if args.setup:
        print("=" * 50)
        print("小米 MiMo TTS - API Key 配置")
        print("=" * 50)
        print()
        print("获取 API Key: https://platform.xiaomimimo.com")
        print()
        api_key = input("请输入你的 MIMO_API_KEY: ").strip()
        if not api_key:
            print("错误: API Key 不能为空")
            sys.exit(1)

        script_dir = Path(__file__).parent.parent
        env_file = script_dir / ".env"

        with open(env_file, "w", encoding="utf-8") as f:
            f.write(f"MIMO_API_KEY={api_key}\n")

        print(f"\n已成功创建配置文件: {env_file}")
        print("下次运行将自动使用此配置")
        return

    if args.list_voices:
        list_voices()
        return

    if not args.text:
        parser.error("请提供要合成的文本 (-t/--text)")

    text = args.text
    if args.singing:
        if text.startswith("(唱歌)") or text.startswith("(sing)"):
            pass
        else:
            text = "(唱歌)" + text

    synthesize(
        text=text,
        output_path=args.output,
        model=args.model,
        voice=args.voice,
        voice_description=args.voice_description,
        styles=args.styles,
        audio_tags=args.audio_tags,
        user_instruction=args.user_instruction,
        audio_format=args.audio_format,
        stream=args.stream,
        optimize_text_preview=args.optimize_text,
    )


if __name__ == "__main__":
    main()
