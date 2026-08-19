# MinerU Windows 安装实录 (2026-06-30)

## 环境
- Windows 10, Python 3.11.15, venv at `D:\Hermes\hermes-agent\.venv`
- 无 GPU, uv 0.7.x, 腾讯云镜像最终可用

## 尝试历程

### 1. uv + 直连 PyPI → 超时/无输出
```
uv pip install "mineru[core]" --python "..."
```
无输出，进程跑了 180s 后 wait 超时。PyPI 直连下载 torch(~2GB) 太慢。

### 2. uv + 清华镜像 → 超时
```
uv pip install "mineru[core]" ... -i https://pypi.tuna.tsinghua.edu.cn/simple
```
120s 超时，无输出。清华镜像此时不通。

### 3. uv + 阿里云镜像 → 超时
```
uv pip install "mineru[core]" ... -i https://mirrors.aliyun.com/pypi/simple
```
30s 超时。阿里云镜像也不通。

### 4. venv 内无 pip
```
python -m pip install "mineru[core]" ...
Error: No module named pip
```
Hermes venv 精简过，没有 pip module。

### 5. uv + 腾讯云镜像 → 锁冲突
```
uv pip install "mineru[core]" ... -i https://mirrors.cloud.tencent.com/pypi/simple/
```
腾讯云镜像能连上，但之前杀掉的进程还锁着缓存：
```
error: Timeout (300s) when waiting for lock on
`D:\sofeware\cache\uv\wheels-v6\pypi\opencv-python\opencv_python-4.13.0.92-cp37-abi3-win_amd64.lock`
```
原因：同时启动了多个 uv 进程（直连+清华+腾讯云），互相抢锁。

### 6. 最终成功 → 腾讯云镜像 + 单进程
进程 `proc_ec51ae4b1597`（腾讯云镜像，pid 2320）最终跑完。
耗时 ~10 分钟，成功安装 mineru 3.4.0 + mineru-vl-utils 1.0.5。

## 最终安装结果

```
mineru                    3.4.0
mineru-vl-utils           1.0.5
onnxruntime               1.27.0
torch                     2.12.1
torchvision               0.27.1
transformers              4.57.6
pypdfium2                 4.30.0
opencv-python             4.13.0.92
```

## 关键教训

1. **只跑一个 uv install 进程**——多个进程抢缓存锁会全部卡死
2. **kill 旧进程后等锁释放**——300s 超时，或手动删 `*.lock` 文件
3. **venv 没 pip → 用 uv pip install**，不要用 `python -m pip`
4. **国内镜像选腾讯云**——清华/阿里在 2026-06 实测不通
5. **mineru 不是 magic_pdf**——v3.x 合并了，不要 `pip install magic-pdf`
