# dangpo_description

Dangpo USV URDF (시판 2 m PE 보트 + 출력 지붕·센서 마스트, 팽창식 아웃리거, T200 ×2, 12 V 100 Ah, 카메라 4, RGB 투광등).
원본: Fusion `dangpo_sim v1` (2026-11-28) 바디별 STL. 수치·가정은 `docs/MODEL_NOTES.md`.

## 프레임
| 프레임 | 위치 | 비고 |
|---|---|---|
| `base_link` | 배 전체 무게중심 (CAD 기준 x 650.7, y 0, z 196.2 mm) | VRX 플러그인이 링크 원점에 힘을 걸기 때문에 원점을 무게중심에 둠 |
| `cad_origin` | Fusion 원점 (선미 바닥 중앙, 선체 바깥면) | 모든 CAD 좌표는 이 프레임 기준 |
| `cam_*_link` / `cam_*_optical_frame` | 렌즈 앞면 중심 | link: +X가 보는 방향 / optical: +Z가 보는 방향 |
| `imu_link`, `gnss_link`, `mast_light_optical` | 제어함 중심 / 마스트 헤드 뒤쪽 위 / 조명 렌즈 | |

축: +X 선수, +Y 좌현(port), +Z 위. left = port.

## 1. WSL에서 RViz로 보기 (Ubuntu 24.04 + ROS 2 Jazzy)

```bash
# 한 번만: 필요한 패키지
sudo apt update
sudo apt install -y ros-jazzy-xacro ros-jazzy-robot-state-publisher \
  ros-jazzy-joint-state-publisher ros-jazzy-joint-state-publisher-gui ros-jazzy-rviz2

# 워크스페이스에 넣고 빌드
mkdir -p ~/ws/2026/dangpo/src
cp -r /mnt/c/Users/JK.Cho/Documents/dangpo_sim/dangpo_description ~/ws/2026/dangpo/src/
cd ~/ws/2026/dangpo
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select dangpo_description
source install/setup.bash

# 실행
ros2 launch dangpo_description display.launch.py            # 슬라이더 창 포함
ros2 launch dangpo_description display.launch.py gui:=false  # 슬라이더 없이
ros2 launch dangpo_description display.launch.py light_r:=1 light_g:=0 light_b:=0   # 조명 렌즈 색(빨강)
```

- 창이 안 뜨면: Windows 11의 WSLg가 켜져 있는지(`echo $DISPLAY` 가 `:0`), `wsl --update` 후 재시작.
- RViz가 검은 화면이거나 바로 죽으면: `export LIBGL_ALWAYS_SOFTWARE=1` 후 다시 실행.
- Fixed Frame은 `base_link`. 왼쪽 RobotModel → Collision Enabled 를 켜면 충돌 형상, TF 에서 카메라 광학 프레임을 확인할 수 있음.
- 질량표 확인: `ros2 run dangpo_description check_model.py`

## 2. Gazebo Harmonic + VRX

VRX(jazzy) 워크스페이스(도커 포함)가 source 된 터미널에서 이 패키지를 같은 워크스페이스에 넣고 빌드한 뒤:

```bash
ros2 launch dangpo_description vrx.launch.py                          # sydney_regatta, WAM-V 스폰 위치
ros2 launch dangpo_description vrx.launch.py rviz:=true cam_width:=960 cam_height:=540   # 느리면 해상도 낮추기
ros2 launch dangpo_description vrx.launch.py world:=stationkeeping_task headless:=true
```

부력은 `vrx::PolyhedraBuoyancyDrag`(박스 196개), 감쇠는 `vrx::SimpleHydrodynamics` 를 씁니다. 둘 다 VRX 플러그인이라 VRX 워크스페이스가 없으면 배가 가라앉습니다. 파도는 월드의 VRX PublisherPlugin 값을 따르고, 파도 발행이 없는 월드에서는 잔잔한 물입니다.

### 토픽
| 토픽 | 타입 | 방향 |
|---|---|---|
| `/dangpo/thrusters/left/thrust`, `/right/thrust` | `std_msgs/Float64` [N], −28.6 ~ +36.4 | ROS → gz |
| `/dangpo/sensors/cameras/{cam_front_port, cam_front_stbd, cam_side_port, cam_side_stbd}/image_raw`, `.../camera_info` | Image / CameraInfo | gz → ROS |
| `/dangpo/sensors/imu/data` | Imu (200 Hz) | gz → ROS |
| `/dangpo/sensors/gps/fix` | NavSatFix (10 Hz) | gz → ROS |
| `/dangpo/odom` (+ `/tf` odom→base_link) | Odometry (실제값) | gz → ROS |
| `/dangpo/battery/state` | BatteryState | gz → ROS |
| `/joint_states` | JointState (프롭) | gz → ROS |

조명 색은 실행 인자 `light_r/g/b`(0~1), 빔 각은 `light_beam_deg`(기본 60°).

hansan의 PWM 노드를 쓰려면 출력 토픽을 위 thrust 토픽으로 바꾸고 T200 12 V 곡선(전진 36.4 N / 후진 28.6 N)으로 맞추면 됩니다. 추진기 전류는 gz 배터리가 빼지 않으므로(상시 부하 42 W만 반영) 그 노드에서 계산하세요.
