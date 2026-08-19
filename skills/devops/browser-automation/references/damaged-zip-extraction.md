# 损坏 ZIP 文件手动提取

## 场景

从 GitHub 等源下载的 ZIP 文件，`file` 命令识别为有效 ZIP，但 Python `zipfile`、`shutil.unpack_archive`、PowerShell `Expand-Archive` 均无法解压（`BadZipFile` / "找不到目录的结尾记录"）。

常见原因：
- 下载中断，中央目录（central directory）不完整
- ZIP64 格式，Python 内置 zipfile 不完全支持
- 文件末尾有额外数据（如 CRX 签名）干扰中央目录解析

## 解决方法：手动解析 Local File Headers

ZIP 文件中的每个文件都有独立的 local file header，即使中央目录损坏，逐个 local header 仍可解析：

```python
import struct, os, zlib

def extract_damaged_zip(src_path, dst_dir):
    """从损坏的 ZIP 中手动提取文件"""
    with open(src_path, 'rb') as f:
        data = f.read()

    os.makedirs(dst_dir, exist_ok=True)
    pos = 0
    count = 0

    while pos < len(data) - 30:
        # 找 local file header 签名 PK\x03\x04
        if data[pos:pos+4] != b'PK\x03\x04':
            pos += 1
            continue

        # 解析 header
        flags, method = struct.unpack('<HH', data[pos+6:pos+10])
        comp_size = struct.unpack('<I', data[pos+18:pos+22])[0]
        name_len = struct.unpack('<H', data[pos+26:pos+28])[0]
        extra_len = struct.unpack('<H', data[pos+28:pos+30])[0]

        # 提取文件名和内容
        name = data[pos+30:pos+30+name_len].decode('latin-1')
        file_start = pos + 30 + name_len + extra_len
        file_data = data[file_start:file_start + comp_size]

        # 解压
        if method == 0:  # stored
            out = file_data
        elif method == 8:  # deflated
            out = zlib.decompress(file_data, -15)
        else:
            out = file_data

        # 跳过目录条目
        if name.endswith('/'):
            os.makedirs(os.path.join(dst_dir, name), exist_ok=True)
        else:
            out_path = os.path.join(dst_dir, name)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, 'wb') as fout:
                fout.write(out)
            count += 1

        pos += 30 + name_len + extra_len + comp_size

    return count
```

## 使用示例

```python
extract_damaged_zip(
    'D:/sofeware/cache/mcp-chrome/extension.zip',
    'D:/sofeware/cache/mcp-chrome/extension_raw'
)
```

## 注意事项

- 如果 ZIP 文件是 CRX3 格式，需要先去除 CRX header（前 12+header_size 字节）
- 提取出来的文件列表可能不完整（中央目录损坏导致某些条目丢失）
- 对 Chrome 扩展来说，只要有 `manifest.json` 和 `background.js` 即可工作，缺少图标不影响
- `latin-1` 解码文件名在中文环境下可能乱码，但不影响文件内容

## 验证扩展有效性

提取后检查：
```bash
ls extension_raw/manifest.json  # 必须存在
cat extension_raw/manifest.json | grep '"name"'
```
