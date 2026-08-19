# 即梦/Seedance 逆向 API 详录

> 基于 zhizinan1997/jimeng-free-api-all (413⭐) 逆向分析
> 已验证时间：2026-07-04

## 认证机制

### 签名算法
每次请求计算 MD5：
```
sign = md5(f"9e2c|{uri的最后7个字符}|{platform}|{version}|{timestamp}||11ac")
```
其中 platform=7, version=5.8.0, timestamp=Unix秒

### Cookie 格式
```
_tea_web_id={随机ID}
is_staff_user=false
store-region=cn-gd
store-region-src=uid
sid_guard={sessionid}%7C{timestamp}%7C5184000%7CMon%2C+03-Feb-2025+08%3A17%3A09+GMT
uid_tt={随机32位hex}
uid_tt_ss={同上}
sid_tt={sessionid}
sessionid={sessionid}
sessionid_ss={sessionid}
```

### 请求头
- `Device-Time`: Unix秒
- `Sign`: 上述签名
- `Sign-Ver`: "1"
- `Appid`: "513695"
- `Appvr`: "5.8.0"
- `Pf`: "7"

### 公共查询参数（所有请求必须带）
- `aid=513695`
- `device_platform=web`
- `region=CN`
- `webId={随机}`

## 核心端点

### 图片/视频生成
POST `/mweb/v1/aigc_draft/generate`
Query: `da_version=3.3.20&web_component_open_flag=1&web_version=7.5.0`

请求体结构：
```json
{
  "extend": {"root_model": "high_aes_general_v40l"},
  "submit_id": "uuid",
  "metrics_extra": "{...JSON字符串...}",
  "draft_content": "{...JSON字符串...}",
  "http_common_info": {"aid": 513695}
}
```

`draft_content` 内 component_list 的 abilities 结构（关键，提示词在这里）：
```json
{
  "type": "",
  "id": "uuid",
  "generate": {
    "type": "",
    "id": "uuid",
    "core_param": {
      "type": "",
      "id": "uuid",
      "model": "high_aes_general_v40l",
      "prompt": "提示词",
      "negative_prompt": "",
      "sample_strength": 0.5,
      "image_ratio": 8,
      "large_image_info": {
        "type": "",
        "id": "uuid",
        "height": 2048,
        "width": 2048,
        "resolution_type": "2k"
      }
    },
    "ability_list": [],
    "history_option": {"type": "", "id": "uuid"},
    "prompt_placeholder_info_list": [],
    "postedit_param": {"type": "", "id": "uuid", "generate_type": 0}
  }
}
```

### 轮询结果
POST `/mweb/v1/get_history_by_ids`
```json
{"history_ids": ["{history_record_id}"]}
```

响应路径：`data.aigc_data[0].item_list[0].status`
- 20/42/45 = 处理中
- 21/50 = 完成
- 30 = 失败

图片 URL 在：`item_list[0].image_list[0].image_url`

## 模型映射

### 图片模型
| 用户名称 | req_key |
|---------|---------|
| 5.0-lite | high_aes_general_v50 |
| 4.7 | high_aes_general_v43 |
| 4.6 | high_aes_general_v42 |
| 4.5 | high_aes_general_v40l |
| 4.1 | high_aes_general_v41 |
| 4.0 | high_aes_general_v40 |
| 3.1 | high_aes_general_v30l_art_fangzhou:general_v3.0_18b |
| 3.0 | high_aes_general_v30l:general_v3.0_18b |

### 视频模型 (Seedance)
| 名称 | req_key |
|------|---------|
| Seedance 2.0 Pro | seedance_2_0_pro |
| Seedance 2.0 Fast | seedance_2_0_fast |
| Seedance 2.0 Mini | seedance_2_0_mini |
| Seedance 1.5 Pro | seedance_1_5_pro |

## 踩坑记录

1. **响应解析**：所有响应数据在 `data` 字段下，不是顶层
2. **2K 被拒**：部分账号 2K 请求返回 1006（积分不足），需降级到 1K
3. **quota 端点**：`/commerce/v1/benefits/user_credit` 部分账号返回 bad request
4. **积分**：每日 66 分，2K 图片消耗约 53 分，1K 约 1 分

## 参考文件

- 可工作的 Python 实现：`D:/Hermes/scripts/jimeng_api.py`
- dreamina CLI v1.4.10：`D:/Hermes/dreamina.exe`（需 VIP）
