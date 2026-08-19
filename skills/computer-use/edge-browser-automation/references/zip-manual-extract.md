# mcp-chrome 扩展损坏 zip 手动提取

当 mcp-chrome 扩展的 zip 文件下载不完整（Python zipfile 报 "File is not a zip file"）但文件头正确（`PK\x03\x04`），可通过手动解析 ZIP Local File Header 逐个提取文件。

## 提取代码

```python
import struct, os, zlib

src = 'extension.zip'
dst = 'extension_output/'
os.makedirs(dst, exist_ok=True)

with open(src, 'rb') as f:
    data = f.read()

pos = 0
while pos < len(data) - 30:
    if data[pos:pos+4] != b'PK\x03\x04':
        pos += 1
        continue
    
    flags, method = struct.unpack('<HH', data[pos+6:pos+10])
    crc32, comp_size, uncomp_size = struct.unpack('<III', data[pos+14:pos+26])
    name_len, extra_len = struct.unpack('<HH', data[pos+26:pos+30])
    
    name = data[pos+30:pos+30+name_len].decode('latin-1')
    file_data_start = pos + 30 + name_len + extra_len
    file_data = data[file_data_start:file_data_start + comp_size]
    
    if method == 0:
        out = file_data
    elif method == 8:
        try: out = zlib.decompress(file_data, -15)
        except: out = file_data
    else:
        out = file_data
    
    if not name.endswith('/'):
        out_path = os.path.join(dst, name)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, 'wb') as fout:
            fout.write(out)
    
    pos += 30 + name_len + extra_len + comp_size
```

## 原因

zip 中央目录在文件末尾，网络中断下载时中央目录损坏但文件数据完整。`file` 命令和 `PK` 头都正常，只有解压时读不到末尾目录才报错。
