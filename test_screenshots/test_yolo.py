from ultralytics import YOLO

# 1. 加载一个预训练好的模型 ('yolov8n.pt' 是官方提供的小型模型)
model = YOLO('yolov8n.pt')

# 2. 对图片进行检测
results = model('gui_for_request_141444.png')

# 3. 展示结果（会弹出一个窗口，图片上框出所有检测到的物体）
results[0].show()
print(results)
# 可选：打印出每个物体的坐标和类别
for box in results[0].boxes:
    # 打印坐标 [x1, y1, x2, y2] 和类别
    print(f'物体位置: {box.xyxy[0].tolist()}, 类别: {model.names[int(box.cls[0])]}')