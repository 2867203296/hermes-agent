"""
即梦/Seedance 逆向 API — 纯 Python 零依赖

基于 jimeng-free-api-all 逆向，支持图片和视频生成。

使用方法:
  1. 浏览器打开 https://jimeng.jianying.com/ 登录
  2. F12 → 应用程序 → Cookies → 复制 sessionid
  3. python jimeng_api.py <sessionid> image "一只猫"
  4. python jimeng_api.py <sessionid> video "海浪拍打礁石"
"""

import sys
import json
import time
import uuid
import hashlib
import urllib.request
import urllib.error

# ── 常量 ──
BASE_URL = "https://jimeng.jianying.com"
ASSISTANT_ID = 513695
VERSION_CODE = "5.8.0"
PLATFORM_CODE = "7"
DRAFT_VERSION = "3.3.20"
WEB_VERSION = "7.5.0"
MIN_VERSION = "3.0.2"
DEVICE_ID = str(int(7e18 + hash(str(time.time())) % 2e18))
WEB_ID = str(int(7e18 + hash(str(uuid.uuid4())) % 2e18))

# 图片模型映射
IMAGE_MODELS = {
    "5.0-lite": "high_aes_general_v50",
    "4.7": "high_aes_general_v43",
    "4.6": "high_aes_general_v42",
    "4.5": "high_aes_general_v40l",
    "4.1": "high_aes_general_v41",
    "4.0": "high_aes_general_v40",
    "3.1": "high_aes_general_v30l_art_fangzhou:general_v3.0_18b",
    "3.0": "high_aes_general_v30l:general_v3.0_18b",
}

# 视频模型映射
VIDEO_MODELS = {
    "seedance-2.0-pro": "seedance_2_0_pro",
    "seedance-2.0-fast": "seedance_2_0_fast",
    "seedance-2.0-mini": "seedance_2_0_mini",
    "seedance-1.5-pro": "seedance_1_5_pro",
    "3.0-pro": "jimeng_video_3_pro",
}

# 比例 -> image_ratio 值
RATIO_MAP = {
    "21:9": 0, "16:9": 1, "3:2": 2, "4:3": 3,
    "1:1": 8, "3:4": 4, "2:3": 5, "9:16": 6,
}

# 分辨率尺寸
DIMENSIONS = {
    "2k": {
        "21:9": (3024, 1296), "16:9": (2560, 1440), "3:2": (2496, 1664),
        "4:3": (2304, 1728), "1:1": (2048, 2048), "3:4": (1728, 2304),
        "2:3": (1664, 2496), "9:16": (1440, 2560),
    },
    "1k": {
        "21:9": (2016, 846), "16:9": (1664, 936), "3:2": (1584, 1056),
        "4:3": (1472, 1104), "1:1": (1328, 1328), "3:4": (1104, 1472),
        "2:3": (1056, 1584), "9:16": (936, 1664),
    }
}


class JimengAPI:
    def __init__(self, sessionid: str):
        self.sessionid = sessionid

    def _sign(self, uri: str, timestamp: str) -> str:
        raw = f"9e2c|{uri[-7:]}|{PLATFORM_CODE}|{VERSION_CODE}|{timestamp}||11ac"
        return hashlib.md5(raw.encode()).hexdigest()

    def _headers(self, uri: str) -> dict:
        ts = str(int(time.time()))
        return {
            "Accept": "application/json, text/plain, */*",
            "Appid": str(ASSISTANT_ID),
            "Appvr": VERSION_CODE,
            "Content-Type": "application/json",
            "Cookie": self._cookie(),
            "Device-Time": ts,
            "Origin": BASE_URL,
            "Pf": PLATFORM_CODE,
            "Referer": f"{BASE_URL}/ai-tool/image",
            "Sign": self._sign(uri, ts),
            "Sign-Ver": "1",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }

    def _cookie(self) -> str:
        uid = str(uuid.uuid4()).replace("-", "")[:32]
        ts = int(time.time())
        sid_guard = f"{self.sessionid}%7C{ts}%7C5184000%7CMon%2C+03-Feb-2025+08%3A17%3A09+GMT"
        parts = [
            f"_tea_web_id={WEB_ID}",
            f"is_staff_user=false",
            f"store-region=cn-gd",
            f"store-region-src=uid",
            f"sid_guard={sid_guard}",
            f"uid_tt={uid}",
            f"uid_tt_ss={uid}",
            f"sid_tt={self.sessionid}",
            f"sessionid={self.sessionid}",
            f"sessionid_ss={self.sessionid}",
        ]
        return "; ".join(parts)

    def _request(self, method: str, path: str, data: dict = None,
                 params: dict = None, timeout: int = 120) -> dict:
        common_params = {
            "aid": str(ASSISTANT_ID),
            "device_platform": "web",
            "region": "CN",
            "webId": WEB_ID,
        }
        if params:
            common_params.update(params)

        qs = "&".join(f"{k}={v}" for k, v in common_params.items())
        url = f"{BASE_URL}{path}?{qs}"
        headers = self._headers(path)
        body = json.dumps(data).encode() if data else None

        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            err = e.read().decode(errors="replace")
            return {"error": f"HTTP {e.code}", "detail": err[:500]}

    def quota(self) -> dict:
        return self._request("POST", "/commerce/v1/benefits/user_credit", {})

    def image(self, prompt, model="4.5", ratio="1:1", resolution="2k", negative=""):
        model_key = IMAGE_MODELS.get(model, IMAGE_MODELS["4.5"])
        ratio_val = RATIO_MAP.get(ratio, 8)
        dims = DIMENSIONS.get(resolution, DIMENSIONS["2k"]).get(ratio, (2048, 2048))
        is_high_res = resolution == "2k" and model not in ("3.1", "3.0")
        submit_id = str(uuid.uuid4())
        component_id = str(uuid.uuid4())

        abilities = {
            "type": "", "id": str(uuid.uuid4()),
            "generate": {
                "type": "", "id": str(uuid.uuid4()),
                "core_param": {
                    "type": "", "id": str(uuid.uuid4()),
                    "model": model_key, "prompt": prompt,
                    "negative_prompt": negative, "sample_strength": 0.5,
                    "image_ratio": ratio_val,
                    "large_image_info": {
                        "type": "", "id": str(uuid.uuid4()),
                        "height": dims[1], "width": dims[0],
                        "resolution_type": resolution,
                    },
                },
                "ability_list": [],
                "history_option": {"type": "", "id": str(uuid.uuid4())},
                "prompt_placeholder_info_list": [],
                "postedit_param": {"type": "", "id": str(uuid.uuid4()), "generate_type": 0},
            },
        }

        draft_content = {
            "type": "draft", "id": str(uuid.uuid4()),
            "min_version": MIN_VERSION, "min_features": [],
            "is_from_tsn": True, "version": DRAFT_VERSION,
            "main_component_id": component_id,
            "component_list": [{
                "type": "image_base_component", "id": component_id,
                "min_version": MIN_VERSION,
                "metadata": {
                    "type": "", "id": str(uuid.uuid4()),
                    "created_platform": 3, "created_platform_version": "",
                    "created_time_in_ms": str(int(time.time() * 1000)), "created_did": "",
                },
                "generate_type": "generate", "aigc_mode": "workbench",
                "abilities": abilities,
            }],
        }

        request_data = {
            "extend": {"root_model": model_key},
            "submit_id": submit_id,
            "metrics_extra": json.dumps({
                "promptSource": "custom", "generateCount": 1, "enterFrom": "click",
                "sceneOptions": json.dumps([{
                    "type": "image", "scene": "ImageBasicGenerate",
                    "modelReqKey": model_key, "resolutionType": resolution,
                    "abilityList": [],
                    "benefitCount": 3 if is_high_res else 1,
                    "reportParams": {"enterSource": "generate", "vipSource": "generate"},
                }]),
                "isBoxSelect": False, "isCutout": False,
                "generateId": submit_id, "isRegenerate": False,
            }),
            "draft_content": json.dumps(draft_content),
            "http_common_info": {"aid": ASSISTANT_ID},
        }

        resp = self._request("POST", "/mweb/v1/aigc_draft/generate", request_data,
            params={"da_version": DRAFT_VERSION, "web_component_open_flag": "1", "web_version": WEB_VERSION})
        if "error" in resp:
            return resp
        data = resp.get("data", {}) or {}
        aigc = data.get("aigc_data", {}) or {}
        history_id = aigc.get("history_record_id") or aigc.get("task", {}).get("history_id")
        if not history_id:
            return {"error": "no history_id", "raw": resp}
        return self._poll(history_id, is_video=False)

    def video(self, prompt, model="seedance-2.0-fast", ratio="16:9", duration=5):
        model_key = VIDEO_MODELS.get(model, VIDEO_MODELS["seedance-2.0-fast"])
        submit_id = str(uuid.uuid4())
        dims = DIMENSIONS["2k"].get(ratio, (2560, 1440))

        abilities = {
            "type": "", "id": str(uuid.uuid4()),
            "generate": {
                "type": "", "id": str(uuid.uuid4()),
                "core_param": {
                    "type": "", "id": str(uuid.uuid4()),
                    "model": model_key, "prompt": prompt,
                    "duration": duration,
                    "large_image_info": {
                        "type": "", "id": str(uuid.uuid4()),
                        "height": dims[1], "width": dims[0],
                        "resolution_type": "2k",
                    },
                },
                "ability_list": [],
                "history_option": {"type": "", "id": str(uuid.uuid4())},
                "prompt_placeholder_info_list": [],
                "postedit_param": {"type": "", "id": str(uuid.uuid4()), "generate_type": 0},
            },
        }

        component_id = str(uuid.uuid4())
        draft_content = {
            "type": "draft", "id": str(uuid.uuid4()),
            "min_version": MIN_VERSION, "min_features": [],
            "is_from_tsn": True, "version": DRAFT_VERSION,
            "main_component_id": component_id,
            "component_list": [{
                "type": "video_base_component", "id": component_id,
                "min_version": MIN_VERSION,
                "metadata": {
                    "type": "", "id": str(uuid.uuid4()),
                    "created_platform": 3, "created_platform_version": "",
                    "created_time_in_ms": str(int(time.time() * 1000)), "created_did": "",
                },
                "generate_type": "generate", "aigc_mode": "workbench",
                "abilities": abilities,
            }],
        }

        request_data = {
            "extend": {"root_model": model_key}, "submit_id": submit_id,
            "metrics_extra": json.dumps({
                "promptSource": "custom", "generateCount": 1, "enterFrom": "click",
                "sceneOptions": json.dumps([{
                    "type": "video", "scene": "VideoBasicGenerate",
                    "modelReqKey": model_key, "resolutionType": "2k",
                    "abilityList": [], "benefitCount": 1,
                }]),
                "generateId": submit_id, "isRegenerate": False,
            }),
            "draft_content": json.dumps(draft_content),
            "http_common_info": {"aid": ASSISTANT_ID},
        }

        resp = self._request("POST", "/mweb/v1/aigc_draft/generate", request_data,
            params={"da_version": DRAFT_VERSION, "web_component_open_flag": "1", "web_version": WEB_VERSION},
            timeout=300)
        if "error" in resp:
            return resp
        data = resp.get("data", {}) or {}
        aigc = data.get("aigc_data", {}) or {}
        history_id = aigc.get("history_record_id") or aigc.get("task", {}).get("history_id")
        if not history_id:
            return {"error": "no history_id", "raw": resp}
        return self._poll(history_id, is_video=True)

    def _poll(self, history_id, is_video=False, max_retries=180):
        for i in range(max_retries):
            time.sleep(2)
            payload = {"history_ids": [history_id]}
            if not is_video:
                payload["image_info"] = {
                    "width": 2048, "height": 2048, "format": "webp",
                    "image_scene_list": [{"scene": "smart_crop", "width": 360, "height": 360,
                        "uniq_key": "smart_crop-w:360-h:360", "format": "webp"}],
                }
            resp = self._request("POST", "/mweb/v1/get_history_by_ids", payload)

            items = resp.get("data", {}).get("aigc_data", [{}])
            if isinstance(items, dict):
                items = [items]
            item_list = items[0].get("item_list", []) if items else []
            if not item_list:
                continue

            status = item_list[0].get("status")
            if status in (21, 50):
                if is_video:
                    video_url = item_list[0].get("video_list", [{}])[0].get("video_url", "")
                    return {"success": True, "video_url": video_url, "history_id": history_id}
                else:
                    urls = []
                    for item in item_list:
                        for img in item.get("image_list", []):
                            urls.append(img.get("image_url", img.get("url", "")))
                    return {"success": True, "urls": urls, "history_id": history_id}
            elif status == 30:
                return {"error": "生成失败", "status": status}
        return {"error": "轮询超时", "history_id": history_id}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法:")
        print("  python jimeng_api.py <sessionid> quota          # 查积分")
        print("  python jimeng_api.py <sessionid> image <提示词>  # 生成图片")
        print("  python jimeng_api.py <sessionid> video <提示词>  # 生成视频")
        sys.exit(1)

    sessionid = sys.argv[1]
    cmd = sys.argv[2]
    api = JimengAPI(sessionid)

    if cmd == "quota":
        result = api.quota()
        if "credit" in result:
            c = result["credit"]
            print(f"赠送积分: {c.get('gift_credit', '?')}")
            print(f"购买积分: {c.get('purchase_credit', '?')}")
            print(f"VIP积分: {c.get('vip_credit', '?')}")
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif cmd == "image":
        prompt = sys.argv[3] if len(sys.argv) > 3 else "一只可爱的猫"
        print(f"生成图片: {prompt}")
        model = sys.argv[4] if len(sys.argv) > 4 else "4.5"
        result = api.image(prompt, model=model)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif cmd == "video":
        prompt = sys.argv[3] if len(sys.argv) > 3 else "海浪拍打礁石"
        print(f"生成视频: {prompt}")
        result = api.video(prompt)
        print(json.dumps(result, ensure_ascii=False, indent=2))
