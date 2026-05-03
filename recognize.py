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
            
        # 1. 影像裁切 (Crop ROI)
        x, y, w, h = config.ROI_TROOPS_PANEL
        
        # 防呆
        frame_h, frame_w = frame.shape[:2]
        if x + w > frame_w or y + h > frame_h:
            logger.error(f"設定的 ROI {config.ROI_TROOPS_PANEL} 超出截圖範圍 {frame_w}x{frame_h}")
            return counts, None

        cropped_roi = frame[y:y+h, x:x+w]
        debug_img = cropped_roi.copy()
        
        # 顏色標示 (撤退用紫色)
        colors = {
            "returning": (255, 0, 255)
        }
        text_y_offset = 20

        # 重複處理每個載入的模板
        for state_name, template_img in self.templates.items():
            # 使用彩色比對，對遊戲圖示更準確
            res = cv2.matchTemplate(cropped_roi, template_img, cv2.TM_CCOEFF_NORMED)
            
            # 印出最高的前五個配對分數供除錯
            flat_res = res.flatten()
            flat_res.sort()
            top_scores = flat_res[-5:][::-1]
            logger.debug(f"[{state_name}] 最高配對分數: {top_scores}")

            loc = np.where(res >= config.MATCH_THRESHOLD)
            
            template_h, template_w = template_img.shape[:2]
            matches = []
            for pt in zip(*loc[::-1]):
                is_new = True
                for mx, my in matches:
                    dist = np.sqrt((pt[0] - mx)**2 + (pt[1] - my)**2)
                    if dist < template_h / 2:
                        is_new = False
                        break
                
                if is_new:
                    matches.append(pt)
                    cv2.rectangle(debug_img, pt, (pt[0] + template_w, pt[1] + template_h), colors.get(state_name, (0, 0, 255)), 2)
            
            count = len(matches)
            counts[state_name] = count
            
            # 在右上/左上加上文字
            cv2.putText(
                debug_img, 
                f"{state_name.capitalize()}: {count}", 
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
    if not os.path.exists(config.TEMPLATE_GATHERING):
        print(f"\n[ERROR] 找不到模板圖片！")
        print(f"請準備一張 '採集中' 的圖示截圖，儲存至：\n{config.TEMPLATE_GATHERING}")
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
