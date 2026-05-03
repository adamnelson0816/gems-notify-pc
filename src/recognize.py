"""
RoK Gather Notifier — Phase 2: 影像裁切與辨識模組
負責從截圖中裁切部隊狀態欄，並使用 OpenCV 模板匹配 (Template Matching) 尋找採集圖示。
"""

import logging
import os
import cv2
import numpy as np

import config

logger = logging.getLogger(__name__)

class ImageRecognizer:
    def __init__(self):
        self.templates = {}
        
        # 僅載入撤退/返回圖示，以節省系統資源
        returning_img = self._load_template(config.TEMPLATE_RETURNING)
        if returning_img is not None:
            self.templates["returning"] = returning_img
        else:
            logger.error("未讀取到撤退模板，請務必將圖檔命名為 returning.png 並放入 templates/ 資料夾內。")

    def _load_template(self, path: str) -> np.ndarray | None:
        if not os.path.exists(path):
            return None
        
        # 以彩色模式讀取 (保留顏色細節，避免形狀相似但顏色不同的圖示誤判)
        template = cv2.imread(path, cv2.IMREAD_COLOR)
        if template is None:
            logger.error(f"讀取圖檔失敗：{path}")
            return None
            
        logger.info(f"已載入模板檔案：{os.path.basename(path)} (尺寸：{template.shape[1]}x{template.shape[0]})")
        return template

    def analyze_frame(self, frame: np.ndarray) -> tuple[dict[str, int], np.ndarray | None]:
        """
        分析取得的截圖畫面，計算有多少部隊處於特定狀態。
        
        Args:
            frame: BGR 格式的全螢幕/視窗截圖陣列
            
        Returns:
            tuple(各狀態數量的字典, 標記過結果的除錯影像)
        """
        counts = {"gathering": 0, "marching": 0}
        
        if not self.templates:
            logger.warning("沒有可用的圖示模板，略過辨識。")
            return counts, None
            
        if frame is None or frame.size == 0:
            return counts, None
            
        # 1. 計算自適應 ROI (方案 A)
        frame_h, frame_w = frame.shape[:2]
        base_w, base_h = getattr(config, 'ROI_BASE_RESOLUTION', (1920, 1080))
        base_x, base_y, base_w_roi, base_h_roi = config.ROI_TROOPS_PANEL
        
        # 假設 UI 依據高度等比例縮放
        scale = frame_h / base_h
        
        # X 座標相對於右邊界 (狀態欄靠右對齊)
        right_offset = base_w - base_x
        right_offset_scaled = int(right_offset * scale)
        
        # 計算縮放後的 ROI，並加上 Padding 容錯
        pad = 30
        x_scaled = frame_w - right_offset_scaled
        y_scaled = int(base_y * scale)
        w_scaled = int(base_w_roi * scale)
        h_scaled = int(base_h_roi * scale)
        
        crop_x = max(0, x_scaled - pad)
        crop_y = max(0, y_scaled - pad)
        crop_w = min(frame_w - crop_x, w_scaled + pad * 2)
        crop_h = min(frame_h - crop_y, h_scaled + pad * 2)
        
        # 防呆
        if crop_w <= 0 or crop_h <= 0:
            logger.error(f"計算出的 ROI 無效，跳過辨識。")
            return counts, None

        cropped_roi = frame[crop_y:crop_y+crop_h, crop_x:crop_x+crop_w]
        debug_img = cropped_roi.copy()
        
        # 顏色標示 (撤退用紫色)
        colors = {
            "returning": (255, 0, 255)
        }
        text_y_offset = 20

        # 重複處理每個載入的模板
        for state_name, template_img in self.templates.items():
            best_matches = []
            
            # 多尺度比對 (Multi-scale matching)
            # 以預估的 scale 為中心，上下浮動尋找最佳匹配
            scales_to_test = [scale * f for f in [0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15]]
            
            top_scores_all_scales = []
            
            for s in scales_to_test:
                s_w = int(template_img.shape[1] * s)
                s_h = int(template_img.shape[0] * s)
                
                # 防呆：模板不能比 ROI 大，且寬高必須大於 0
                if s_w <= 0 or s_h <= 0 or s_w > cropped_roi.shape[1] or s_h > cropped_roi.shape[0]:
                    continue
                    
                resized_template = cv2.resize(template_img, (s_w, s_h))
                
                # 使用彩色比對
                res = cv2.matchTemplate(cropped_roi, resized_template, cv2.TM_CCOEFF_NORMED)
                
                # 記錄最高分供除錯
                top_scores_all_scales.append(np.max(res))
                
                loc = np.where(res >= config.MATCH_THRESHOLD)
                
                for pt in zip(*loc[::-1]):
                    # 記錄：X, Y, 寬, 高, 分數
                    best_matches.append((pt[0], pt[1], s_w, s_h, res[pt[1], pt[0]]))

            if top_scores_all_scales:
                logger.debug(f"[{state_name}] 多尺度最高配對分數: {sorted(top_scores_all_scales, reverse=True)[:3]}")

            # 進行 Non-Maximum Suppression (NMS) 去除不同尺度間的重複標記
            # 依據分數由高到低排序
            best_matches.sort(key=lambda x: x[4], reverse=True)
            final_matches = []
            
            for match in best_matches:
                mx, my, mw, mh, mscore = match
                is_new = True
                for fx, fy, fw, fh in final_matches:
                    # 如果兩個框的中心距離太近，視為同一個目標
                    dist = np.sqrt((mx + mw/2 - (fx + fw/2))**2 + (my + mh/2 - (fy + fh/2))**2)
                    if dist < max(mh, fh) * 0.5:
                        is_new = False
                        break
                
                if is_new:
                    final_matches.append((mx, my, mw, mh))
            
            count = len(final_matches)
            counts[state_name] = count
            
            # 畫框與計數
            for mx, my, mw, mh in final_matches:
                cv2.rectangle(debug_img, (mx, my), (mx + mw, my + mh), colors.get(state_name, (0, 0, 255)), 2)
            
            # 在右上/左上加上文字
            cv2.putText(
                debug_img, 
                f"{state_name.capitalize()}: {count} (Scale: {scale:.2f})", 
                (5, text_y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.5, 
                colors.get(state_name, (0, 0, 255)), 
                2
            )
            text_y_offset += 20
        
        return counts, debug_img

# -------------------------------------------------------------
# Phase 2 獨立驗證入口
# -------------------------------------------------------------
if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    print("=" * 60)
    print("  RoK Gather Notifier — Phase 2: 影像辨識測試")
    print("=" * 60)
    
    # 檢查模板是否存在
    if not os.path.exists(config.TEMPLATE_RETURNING):
        print(f"\n[ERROR] 找不到模板圖片！")
        print(f"請準備一張 '撤退中' 的圖示截圖，儲存至：\n{config.TEMPLATE_RETURNING}")
        exit()
        
    # 直接讀取我們在 Phase 1 錄製好的截圖進行測試
    test_image_path = config.DEBUG_SCREENSHOT_PATH
    if not os.path.exists(test_image_path):
        print(f"\n[ERROR] 找不到測試圖片：{test_image_path}")
        print("請先執行 Phase 1 (capture.py) 來產生測試截圖。")
        exit()
        
    print("[1/2] 讀取測試圖片與模板...")
    test_img = cv2.imread(test_image_path)
    
    recognizer = ImageRecognizer()
    
    print("\n[2/2] 執行模板匹配與部隊數量計算...")
    counts, debug_res = recognizer.analyze_frame(test_img)
    
    print(f"\n🎉 測試完成！")
    print(f"  - 撤退中：{counts.get('returning', 0)} 隊")
    
    if debug_res is not None:
        debug_out_path = os.path.join(os.path.dirname(__file__), "debug_roi_match.png")
        cv2.imwrite(debug_out_path, debug_res)
        print(f"👉 裁切辨識的除錯影像已儲存至：{debug_out_path}")
        print("請開啟該圖片，確認綠色框框是否精準框住採集圖示。")
        
    print("=" * 60)
