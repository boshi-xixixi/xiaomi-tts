# Xiaomi MiMo TTS

小米 MiMo 语音合成工具，支持 MiMo-V2.5-TTS 系列模型的语音合成。

## 功能特性

- **预置音色合成** - 支持冰糖、茉莉、苏打、白桦等多种预置音色
- **音色设计** - 通过文本描述自定义音色
- **音色克隆** - 通过音频样本克隆音色
- **风格控制** - 支持情绪、方言、角色扮演、唱歌等多种风格
- **音频标签** - 精细控制呼吸、叹气、轻笑等音频特征
- **自然语言指令** - 用自然语言描述想要的语音风格
- **导演模式** - 从角色、场景、指导三维度刻画人物
- **流式输出** - 支持实时流式音频合成

## 安装

```bash
# 克隆项目
git clone https://github.com/yourusername/xiaomi-tts.git
cd xiaomi-tts

# 安装依赖
pip install openai

# 流式调用还需
pip install numpy soundfile
```

## 快速开始

### 配置 API Key

1. 获取 API Key: https://platform.xiaomimimo.com
2. 配置方式（选择一种）：

**方式 1: 环境变量**
```bash
export MIMO_API_KEY="your-api-key"
```

**方式 2: .env 文件**
```bash
cp .env.example .env
# 编辑 .env 文件，填写你的 API Key
```

**方式 3: 交互式配置**
```bash
python scripts/xiaomi_tts.py --setup
```

### 基础合成

```bash
# 使用预置音色
python scripts/xiaomi_tts.py -t "你好世界" -o output.wav

# 指定音色
python scripts/xiaomi_tts.py -t "你好世界" -o output.wav -v "冰糖"
```

### 风格控制

```bash
# 使用风格标签
python scripts/xiaomi_tts.py -t "今天天气真好" -o output.wav -v "冰糖" -s "开心" "活泼"

# 使用自然语言指令
python scripts/xiaomi_tts.py -t "你好" -o output.wav -u "用轻快上扬的语调，语速稍快"

# 唱歌模式
python scripts/xiaomi_tts.py -t "原谅我这一生不羁放纵爱自由" -o song.wav --singing
```

### 音色设计

```bash
python scripts/xiaomi_tts.py --model voicedesign \
  -vd "温暖的中年女性声音，语速缓慢" \
  -t "你好" -o output.wav
```

## 预置音色

| 音色 | 语言 | 性别 |
|------|------|------|
| 冰糖 (默认) | 中文 | 女性 |
| 茉莉 | 中文 | 女性 |
| 苏打 | 中文 | 男性 |
| 白桦 | 中文 | 男性 |
| Mia (默认) | 英文 | 女性 |
| Chloe | 英文 | 女性 |
| Milo | 英文 | 男性 |
| Dean | 英文 | 男性 |

查看全部音色：`python scripts/xiaomi_tts.py --list-voices`

## 模型

| 模型 | 说明 |
|------|------|
| `mimo-v2.5-tts` | 预置音色合成，支持唱歌 |
| `mimo-v2.5-tts-voicedesign` | 文本设计音色 |
| `mimo-v2.5-tts-voiceclone` | 音频克隆音色 |

## Python 集成

```python
from scripts.xiaomi_tts import synthesize

# 基础合成
synthesize(
    text="你好世界",
    output_path="output.wav",
    voice="冰糖"
)

# 带风格
synthesize(
    text="今天天气真好",
    output_path="output.wav",
    voice="冰糖",
    styles=["开心", "活泼"],
    user_instruction="用轻快上扬的语调"
)
```

## 完整参数

```bash
python scripts/xiaomi_tts.py --help
```

| 参数 | 说明 |
|------|------|
| `-t, --text` | 要合成的文本 (必填) |
| `-o, --output` | 输出路径 (默认: output.wav) |
| `-m, --model` | tts/voicedesign/voiceclone (默认: tts) |
| `-v, --voice` | 预置音色名称 |
| `-vd, --voice-description` | 音色描述 (仅 voicedesign 需要) |
| `-s, --styles` | 风格标签列表 |
| `-u, --user-instruction` | 自然语言风格指令 |
| `--stream` | 使用流式调用 |
| `--singing` | 启用唱歌模式 |
| `--list-voices` | 列出所有预置音色 |
| `--setup` | 配置 API Key 向导 |

## 风格标签

完整风格标签列表请参考 [SKILL.md](SKILL.md)。

## License

MIT
