# 即梦 API 逆向细节

## 签名机制

```
sign = MD5("9e2c|{uri最后7个字符}|{platform}|{version}|{timestamp}||11ac")
其中: platform="7", version="5.8.0"
```

## 必需请求头

```
Appid: 513695
Appvr: 5.8.0
Pf: 7
Device-Time: {unix_timestamp_seconds}
Sign: {md5_signature}
Sign-Ver: 1
Cookie: sessionid=xxx; sessionid_ss=xxx; sid_guard=xxx; ...
Origin: https://jimeng.jianying.com
Referer: https://jimeng.jianying.com/ai-tool/image
```

## 公共查询参数（所有请求必带）

```
aid=513695&device_platform=web&region=CN&webId={随机19位数字}
```

## 图片生成请求结构

```
POST /mweb/v1/aigc_draft/generate
query: da_version=3.3.20&web_component_open_flag=1&web_version=7.5.0

body: {
  extend: { root_model: "high_aes_general_v40l" },
  submit_id: uuid,
  metrics_extra: json_string({...}),
  draft_content: json_string({
    type: "draft",
    main_component_id: uuid,
    component_list: [{
      type: "image_base_component",
      metadata: { created_platform: 3, created_time_in_ms: timestamp_ms },
      generate_type: "generate",
      aigc_mode: "workbench",
      abilities: {
        generate: {
          core_param: {
            model: "high_aes_general_v40l",
            prompt: "提示词",
            image_ratio: 8,  // 1:1=8, 16:9=1, 9:16=6 ...
            large_image_info: { width, height, resolution_type: "2k" }
          }
        }
      }
    }]
  }),
  http_common_info: { aid: 513695 }
}
```

## 轮询结果

```
POST /mweb/v1/get_history_by_ids
body: { history_ids: [id], image_info: { width:2048, height:2048, format:"webp" } }

状态码: 20/42/45=处理中, 21/50=完成, 30=失败
```

## Cookie 生成

```python
def _cookie(sessionid):
    uid = uuid4().hex[:32]
    ts = int(time.time())
    sid_guard = f"{sessionid}%7C{ts}%7C5184000%7CMon%2C+03-Feb-2025+08%3A17%3A09+GMT"
    return f"_tea_web_id={web_id}; is_staff_user=false; store-region=cn-gd; store-region-src=uid; sid_guard={sid_guard}; uid_tt={uid}; uid_tt_ss={uid}; sid_tt={sessionid}; sessionid={sessionid}; sessionid_ss={sessionid}"
```

## 图片模型映射

| 模型名 | model_req_key |
|--------|--------------|
| 5.0-lite | high_aes_general_v50 |
| 4.7 | high_aes_general_v43 |
| 4.6 | high_aes_general_v42 |
| 4.5 | high_aes_general_v40l |
| 4.1 | high_aes_general_v41 |
| 4.0 | high_aes_general_v40 |
| 3.1 | high_aes_general_v30l_art_fangzhou:general_v3.0_18b |

## 视频模型映射

| 模型名 | model_req_key |
|--------|--------------|
| seedance-2.0-pro | seedance_2_0_pro |
| seedance-2.0-fast | seedance_2_0_fast |
| seedance-2.0-mini | seedance_2_0_mini |
| seedance-1.5-pro | seedance_1_5_pro |
