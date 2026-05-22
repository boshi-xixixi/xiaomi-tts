# 小米 MiMo TTS API 参考

## API 端点

**基础 URL:** `https://api.xiaomimimo.com/v1`

**认证:** Header `api-key: $MIMO_API_KEY`

## 模型列表

| 模型名称 | Model ID | 功能 | 支持预置音色 | 支持音色设计 | 支持音色克隆 | 支持唱歌 |
|---|---|---|---|---|---|---|
| MiMo-V2.5-TTS | `mimo-v2.5-tts` | 预置音色合成 | ✓ | ✗ | ✗ | ✓ |
| MiMo-V2.5-TTS-VoiceDesign | `mimo-v2.5-tts-voicedesign` | 文本设计音色 | ✗ | ✓ | ✗ | ✗ |
| MiMo-V2.5-TTS-VoiceClone | `mimo-v2.5-tts-voiceclone` | 音频克隆音色 | ✗ | ✗ | ✓ | ✗ |

## 预置音色

| 音色名 | Voice ID | 语言 | 性别 |
|---|---|---|---|
| MiMo-默认 | `mimo_default` | 集群而异 | - |
| 冰糖 | `冰糖` | 中文 | 女性 |
| 茉莉 | `茉莉` | 中文 | 女性 |
| 苏打 | `苏打` | 中文 | 男性 |
| 白桦 | `白桦` | 中文 | 男性 |
| Mia | `Mia` | 英文 | 女性 |
| Chloe | `Chloe` | 英文 | 女性 |
| Milo | `Milo` | 英文 | 男性 |
| Dean | `Dean` | 英文 | 男性 |

## 请求参数

### messages 数组

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| role | string | 是 | "user" 或 "assistant" |
| content | string | 是 | 文本内容 |

**重要规则：**
- `assistant` role 的消息包含要合成的文本
- `user` role 的消息包含风格指令（可选）
- `mimo-v2.5-tts-voicedesign` 模型时 `user` role 为必填

### audio 对象

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| format | string | 是 | "wav" 或 "pcm16" |
| voice | string | 否 | 音色 ID（仅 mimo-v2.5-tts 模型） |
| optimize_text_preview | boolean | 否 | 是否智能润色文本 |

### stream 参数

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| stream | boolean | 否 | false | 是否使用流式调用 |

## 调用示例

### Curl - 预置音色

```bash
curl --location --request POST 'https://api.xiaomimimo.com/v1/chat/completions' \
  --header "api-key: $MIMO_API_KEY" \
  --header 'Content-Type: application/json' \
  --data-raw '{
    "model": "mimo-v2.5-tts",
    "messages": [
      {
        "role": "user",
        "content": "Bright, bouncy, slightly sing-song tone"
      },
      {
        "role": "assistant",
        "content": "Hey boss — guess what? I passed!"
      }
    ],
    "audio": {
      "format": "wav",
      "voice": "Chloe"
    }
  }'
```

### Curl - 唱歌模式

```bash
curl --location --request POST 'https://api.xiaomimimo.com/v1/chat/completions' \
  --header "api-key: $MIMO_API_KEY" \
  --header 'Content-Type: application/json' \
  --data-raw '{
    "model": "mimo-v2.5-tts",
    "messages": [
      {
        "role": "assistant",
        "content": "(唱歌)原谅我这一生不羁放纵爱自由"
      }
    ],
    "audio": {
      "format": "wav",
      "voice": "白桦"
    }
  }'
```

### Curl - 音色设计

```bash
curl --location --request POST 'https://api.xiaomimimo.com/v1/chat/completions' \
  --header "api-key: $MIMO_API_KEY" \
  --header 'Content-Type: application/json' \
  --data-raw '{
    "model": "mimo-v2.5-tts-voicedesign",
    "messages": [
      {
        "role": "user",
        "content": "一位年迈的老先生，说带北方口音的普通话，语速缓慢而沉稳"
      },
      {
        "role": "assistant",
        "content": "从前有座山，山上有个庙..."
      }
    ],
    "audio": {
      "format": "wav",
      "optimize_text_preview": true
    }
  }'
```

### Python - 非流式

```python
import os
from openai import OpenAI
import base64

client = OpenAI(
    api_key=os.environ.get("MIMO_API_KEY"),
    base_url="https://api.xiaomimimo.com/v1"
)

completion = client.chat.completions.create(
    model="mimo-v2.5-tts",
    messages=[
        {
            "role": "user",
            "content": "用轻快上扬的语调"
        },
        {
            "role": "assistant",
            "content": "你好世界！"
        }
    ],
    audio={
        "format": "wav",
        "voice": "冰糖"
    }
)

message = completion.choices[0].message
audio_bytes = base64.b64decode(message.audio.data)

with open("audio_file.wav", "wb") as f:
    f.write(audio_bytes)
```

### Python - 流式

```python
import base64
import os
import numpy as np
import soundfile as sf
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get("MIMO_API_KEY"),
    base_url="https://api.xiaomimimo.com/v1"
)

completion = client.chat.completions.create(
    model="mimo-v2.5-tts",
    messages=[
        {
            "role": "user",
            "content": "用轻快上扬的语调"
        },
        {
            "role": "assistant",
            "content": "你好世界！"
        }
    ],
    audio={
        "format": "pcm16",
        "voice": "冰糖"
    },
    stream=True
)

# 24kHz PCM16LE mono audio
collected_chunks: np.ndarray = np.array([], dtype=np.float32)

for chunk in completion:
    if not chunk.choices:
        continue
    delta = chunk.choices[0].delta
    audio = getattr(delta, "audio", None)

    if audio is not None:
        assert isinstance(audio, dict), f"Expected audio to be a dict, got {type(audio)}"
        pcm_bytes = base64.b64decode(audio["data"])
        np_pcm = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        collected_chunks = np.concatenate((collected_chunks, np_pcm))
        print(f"Received audio chunk of size {len(pcm_bytes)} bytes")

os.makedirs("tmp", exist_ok=True)
sf.write("tmp/output.wav", collected_chunks, samplerate=24000)
print("Audio saved to tmp/output.wav")
```

## 风格控制

### 自然语言控制（放在 role: user）

- 直接用自然语言描述想要的语音风格
- 支持多风格切换、多情绪混合、多粒度控制
- 支持导演模式（角色、场景、指导三维度）

### 音频标签控制（放在 role: assistant）

| 类型 | 标签 |
|---|---|
| 基础情绪 | 开心/悲伤/愤怒/恐惧/惊讶/兴奋/委屈/平静/冷漠 |
| 复合情绪 | 怅然/欣慰/无奈/愧疚/释然/嫉妒/厌倦/忐忑/动情 |
| 整体语调 | 温柔/高冷/活泼/严肃/慵懒/俏皮/深沉/干练/凌厉 |
| 音色定位 | 磁性/醇厚/清亮/空灵/稚嫩/苍老/甜美/沙哑/醇雅 |
| 人设腔调 | 夹子音/御姐音/正太音/大叔音/台湾腔 |
| 方言 | 东北话/四川话/河南话/粤语 |
| 角色扮演 | 孙悟空/林黛玉 |
| 唱歌 | 唱歌/sing/singing |
| 语速与节奏 | 吸气/深呼吸/叹气/长叹一口气/喘息/屏息 |
| 情绪状态 | 紧张/害怕/激动/疲惫/委屈/撒娇/心虚/震惊/不耐烦 |
| 语音特征 | 颤抖/声音颤抖/变调/破音/鼻音/气声/沙哑 |
| 哭笑表达 | 笑/轻笑/大笑/冷笑/抽泣/呜咽/哽咽/嚎啕大哭 |

**格式：**
- 整体风格: `(风格)待合成内容`
- 支持括号: `()`、`（）`、`[]`
- 多风格: `(风格1 风格2)内容`
- 细粒度: 任意位置 `[标签]`

## 返回格式

### 非流式返回

```json
{
  "choices": [
    {
      "message": {
        "audio": {
          "data": "<base64 encoded audio>"
        }
      }
    }
  ]
}
```

### 流式返回

每个 chunk 的 delta.audio.data 包含 base64 编码的 PCM 音频片段。

## 注意事项

1. 流式调用时音频格式必须为 `pcm16`
2. 音频采样率: 24000 Hz
3. 音频格式: PCM 16-bit LE mono
4. 唱歌模式歌词建议使用中文
