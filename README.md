# 🐦 Camera-Controlled Flappy Bird (Color Tracking & Physics)

This project is a sophisticated remake of the classic Flappy Bird game, utilizing **OpenCV** and **HSV Color Segmentation** to allow players to control the game via real-world object movement.

## 🛠️ Engineering & Technical Highlights
* **HSV-Based Color Tracking:** Implemented a robust detection system using `cv2.inRange` to track specific color markers (Default: Red) in real-time. This serves as the primary input method for game interaction.
* **Dynamic Jump Mechanics:** Developed a coordinate-based trigger where crossing a specific **Y-axis threshold** (`JUMP_THRESHOLD_Y`) initiates a bird's jump, replacing traditional keyboard inputs.
* **Advanced Bird Physics:** Integrated gravity-based displacement calculations and a **limited jump recharge system** (`MAX_JUMPS`), adding a strategic resource management layer to the gameplay.
* **Input Debouncing & Stability:** Implemented a temporal buffer (`JUMP_DEBOUNCE_MS`) to prevent erratic jump triggers caused by rapid sensor fluctuations.

## 🧠 Technical Challenges Solved
1. **Real-time Image Processing:** Optimized the vision pipeline by resizing and flipping camera frames to ensure low-latency responsiveness during high-speed gameplay.
2. **Visual Feedback Integration:** Developed an on-screen debug overlay that displays the jump threshold and object coordinates directly on the live camera feed.
3. **Collision Detection:** Utilized `pygame.Rect.colliderect` for precise spatial analysis between the bird and dynamically generated obstacles.

## 🚀 Technologies Used
* **Python:** Core system development.
* **OpenCV:** Real-time color segmentation and contour analysis.
* **Pygame:** Physics simulation, rendering, and game loop management.
* **NumPy:** Matrix-based image processing and coordinate transformations.

---
### 🤝 Contributors
* **Enes Malik Dincer** ([@RelonViFleppy](https://github.com/RelonViFleppy)) - Core Physics Engine, Color Tracking Logic, and Integration.
* **                                                                         - Contribution to Vision Sensor Calibration and UI Design.
