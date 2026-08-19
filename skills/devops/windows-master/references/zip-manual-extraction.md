# ZIP 手动提取 — Python zipfile 失败时的兜底方案

> 2026-07-04 实战。mcp-chrome 扩展的 extension.zip 文件头正确（PK\x03\x04）但 Python zipfile 报 "not a zip file"，PowerShell Expand-Archive 也失败。

## 症状

- `file` 命令识别为 `Zip archive data, at least v1.0 to extract`
- 文件开头：`PK\x03\x04` — 正确的 ZIP local file header
- Python `zipfile.ZipFile()` 报 `BadZipFile: File is not a zip file`
- `shutil.unpack_archive()` 同样失败
- 可能原因：ZIP64 格式、central directory 损坏、下载中断

## 解决方案：手动遍历 local file headers

ZIP 文件中每个文件独立存储在 local file header 中，不依赖 central directory：

```python
import struct, os, zlib

def extract_broken_zip(src, dst):
    with open(src, 'rb') as f:
        data = f.read()

    os.makedirs(dst, exist_ok=True)
    pos = 0
    count = 0

    while pos < len(data) - 30:
        if data[pos:pos+4] != b'PK\x03\x04':
            pos += 1
            continue

        # Parse header: version(2) + flags(2) + method(2) + ...
        flags, method = struct.unpack('<HH', data[pos+6:pos+10])
        crc32, comp_size, uncomp_size = struct.unpack('<III', data[pos+14:pos+26])
        name_len, extra_len = struct.unpack('<HH', data[pos+26:pos+30])

        name = data[pos+30:pos+30+name_len].decode('latin-1')
        file_data_start = pos + 30 + name_len + extra_len
        file_data = data[file_data_start:file_data_start + comp_size]

        # method 0 = stored, 8 = deflated
        if method == 0:
            out = file_data
        elif method == 8:
            out = zlib.decompress(file_data, -15)
        else:
            out = file_data

        if not name.endswith('/'):
            out_path = os.path.join(dst, name)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, 'wb') as fout:
                fout.write(out)
            count += 1

        pos += 30 + name_len + extra_len + comp_size

    return count
```

### 字段说明

| 偏移 | 大小 | 字段 |
|------|------|------|
| 0 | 4 | 签名 `PK\x03\x04` |
| 4 | 2 | 最低版本 |
| 6 | 2 | 通用标志位 |
| 8 | 2 | 压缩方法（0=store, 8=deflate） |
| 14 | 4 | CRC-32 |
| 18 | 4 | 压缩后大小 |
| 22 | 4 | 压缩前大小 |
| 26 | 2 | 文件名长度 |
| 28 | 2 | 扩展字段长度 |
| 30 | N | 文件名 |
| 30+N | M | 扩展字段 |
| 30+N+M | C | 文件数据 |

## 结果

965KB 的 extension.zip 成功提取 10 个文件：background.js, manifest.json, popup.html 等，可正常作为 Edge 扩展加载。
