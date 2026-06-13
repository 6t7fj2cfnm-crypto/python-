# Dreamina — 即梦AI全能生成 CLI

基于 **火山引擎即梦 API** 的 Python 命令行工具，一站式生成图片和视频。

## 快速开始

### 1. 安装

```bash
pip install requests
```

### 2. 配置凭证

```bash
# 方式一：交互式配置
python dreamina.py auth

# 方式二：环境变量
set VOLC_AK=your_access_key
set VOLC_SK=your_secret_key

# 方式三：配置文件 ~/.dreamina/config.json
echo {"ak":"xxx","sk":"xxx"} > %USERPROFILE%\.dreamina\config.json
```

> 🔑 **申请地址**: https://console.volcengine.com/iam/keymanage

### 3. 使用

```bash
# 文生图
python dreamina.py t2i -p "赛博朋克东京夜景，霓虹灯，雨夜" --ratio 16:9

# 文生视频
python dreamina.py t2v -p "日落海滩，金色阳光洒在海面上，海浪轻轻拍打沙滩" --duration 5

# 图生视频
python dreamina.py i2v -i photo.jpg -p "微风吹动树叶" --motion gentle

# 数字人
python dreamina.py human -i portrait.jpg -a voice.mp3 -p "自然微笑"

# 列出所有能力
python dreamina.py models
```

## 所有命令

| 命令 | 别名 | 功能 | 必填参数 | 可选参数 |
|------|------|------|---------|---------|
| `text2image` | `t2i`, `img` | 文生图 | `--prompt` | `--ratio`, `--seed` |
| `image2image` | `i2i` | 图生图 | `--image`, `--prompt` | `--ratio`, `--seed` |
| `text2video` | `t2v`, `vid` | 文生视频 | `--prompt` | `--duration`, `--motion`, `--ratio` |
| `image2video` | `i2v` | 图生视频 | `--image` | `--prompt`, `--duration`, `--motion`, `--ratio` |
| `omnihuman` | `human`, `digital` | 数字人 | `--image`, `--audio` | `--prompt` |

## 全局选项

| 选项 | 简写 | 说明 | 默认 |
|------|------|------|------|
| `--ak` |  | Access Key | 环境/配置 |
| `--sk` |  | Secret Key | 环境/配置 |
| `--ratio` |  | 画面比例 | `16:9` |
| `--resolution` |  | 分辨率 | `2k` |
| `--seed` |  | 随机种子 | 随机 |
| `--output` | `-o` | 输出目录 | `./output` |
| `--poll` |  | 轮询间隔(秒) | `10` |
| `--quiet` | `-q` | 静默模式 | off |

## 支持的比例

```
1:1  → 1024×1024    16:9 → 1280×720
4:3  → 1152×896     9:16 → 720×1280
3:4  → 896×1152     21:9 → 1344×576
                     9:21 → 576×1344
```

## 视频参数

- **时长**: 3s, 5s, 10s
- **运镜**: `gentle`(柔和) / `natural`(自然) / `dramatic`(强烈)
- **可在 prompt 中嵌入**: `[motion:gentle] 描述文本 [duration:5s]`
