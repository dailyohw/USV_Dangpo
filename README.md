```markdown
# Dangpo — `dangpo_description`

URDF/Xacro description package for the **Dangpo** Unmanned Surface Vehicle (USV), built from Fusion `dangpo_sim` v1 body STL meshes. *(Last updated: 2026-11-28)*

---

## Coordinate Frames

* **`base_link`**: Overall vessel Center of Gravity (CoG) at `(650.7, 0, 196.2) mm` in CAD coordinates. Because VRX `SimpleHydrodynamics` and `PolyhedraBuoyancyDrag` sample velocity and apply forces at the link origin, placing the origin at the stern bottom causes heave damping to amplify pitch and diverge (verified in Gazebo).
* **`cad_origin`**: Fusion origin (center of the stern bottom). All component meshes are referenced to this frame.

---

## Mass Budget

* **Total Mass**: `49.89 kg`
* **Center of Gravity (CoG)**: `(651.2, −0.1, 203.3) mm`

| Link / Component | Mass (kg) | CoG (mm) | Basis / Notes |
| :--- | :---: | :---: | :--- |
| **Hull** (`cad_origin`) | 20.00 | `(771.4, 0, 141.6)` | Upper bound of commercial spec (18–20 kg). Geometry and inertia scaled from Fusion 4 mm PE model (22.06 kg) to 20 kg. |
| **Battery (12 V 100 Ah LiFePO4) + 4 Mounts** | 11.095 | `(365.0, 0, 136.5)` | Battery 11.0 kg + PETG mounts 0.095 kg. |
| **Control Box** (red box, front bay floor) | 3.000 | `(974.5, 0, 117.0)` | Estimated: Jetson Orin Nano, 2× ESC, DC-DC, fuse, IMU, harness, 3D-printed enclosure (`183 × 346 × 150 mm`, `x: 883~1066`, `y: ±173`, `z: 42~192`). |
| **T200 + Bracket** (Left & Right) | 0.973 × 2 | `(131.8, ±180, −25.4)` | T200 0.427 kg (excluding 0.02 kg prop) + bracket 0.566 kg. |
| **Propeller** (Left & Right) | 0.020 × 2 | `(115, ±180, −60)` | Continuous joint, driven by `gz Thruster`. |
| **4× Access Hatches** | 0.514 | — | PETG. |
| **Outrigger Bar** | 0.670 | `(527, 0, 250)` | Estimated split of 2.975 kg spec: bar 0.67 kg / float 0.95 kg / bracket 0.2025 kg. |
| **Float + Bracket** (Left & Right) | 1.153 × 2 | `(526.8, ±776.6, 232.4)` | Inflatable PVC: inertia calculated as a thin shell (surface distribution). Buoyancy volume: `39.0 L` each. |
| **Roof** | 7.715 | `(803.2, 0, 376.9)` | PETG 3 mm shell (Fusion). |
| **Mast** (mount, support bar, lower, head, rear cover) | 2.086 | `(714.4, 0, 614.9)` | PETG (Fusion document value; steel material from `dangpo_sim` doc is not used). |
| **Light + Bracket** | 0.280 | `(761.0, 0, 947.9)` | Estimated (needs weighing). 10 W RGB, 12 V, pitched 6° downward. |
| **4× Cameras** | 0.045 × 4 | — | IP67 GMSL2, 30 mm class. |
| **GNSS Antenna** | 0.050 | `(675, 0, 895)` | Estimated. |

### 210 kg Payload Capacity
* **Outer Hull Volume**: `408 L` up to the sheer line (`z = 320 mm`); `355 L` below the rim (`z = 290 mm`).
* At full load (`20 kg` hull + `210 kg` payload = `230 kg`), level draft is `202 mm` with `118 mm` freeboard (~1/3 freeboard remaining), matching the commercial 210 kg payload rating.
* Current payload is `29.9 kg` (14% of capacity). Since the simulator uses the full outer hull volume for buoyancy, the vessel floats realistically up to ~230 kg and sinks past 355 L displacement.

---

## Hydrostatics & Hydrodynamics

### Hydrostatic Equilibrium (Freshwater, Calm Water)

| Parameter | Mesh (Exact) | URDF Buoyancy Boxes | Gazebo Measured |
| :--- | :---: | :---: | :---: |
| **Stern Draft** | 53.5 mm | 53.6 mm | 53.6 mm |
| **Draft at `x = 1070`** | 56.8 mm | 56.7 mm | — |
| **Trim** (+ bow down) | +0.175° | +0.170° | +0.171° |
| **$GM_T$ / $GM_L$** | 0.807 / 3.94 m | 0.802 / 3.94 m | — |
| **Waterplane Area** | 1.07 m² | 1.09 m² | — |

* **`base_link` Spawn Height**: `0.141 m` above the waterline.
* **T200 Duct Top**: `65 mm` below the waterline.
* **Float Bottom Clearance**: `52 mm` above the waterline (touches water at ~4.5° heel). Restoring buoyancy per float: `9.3 kgf` @ 10°, `26.9 kgf` @ 20°, `34.5 kgf` @ 30°.
* **Righting Arm ($GZ$)**: `80 mm` @ 5°, `269 mm` @ 10°, `498 mm` @ 20°, `543 mm` @ 25° (max).

### Buoyancy Model (`vrx::PolyhedraBuoyancyDrag`)
* **Buoyancy Boxes**: 136 boxes for the hull (`408 L`), 30 boxes × 2 for the floats (`39.0 L` each). Generated via a 10 mm grid vertical raycast heightmap into horizontal slabs (10 layers × 125 mm strips for the hull; 6 layers × 250 mm for the floats). Each box independently samples wave height.
* **Plugin Drag**: Linear and angular drag are set to `0` (otherwise multiplied by the number of boxes and link mass, causing excessive drag). Hydrodynamic damping is handled solely by `SimpleHydrodynamics`.
* **Default Wave Gain**: Set to `0` (follows world wave topics when published). Without this default, the VRX plugin generates a standalone PMS gain 1 wave even in calm worlds.

### Damping (`SimpleHydrodynamics` — Estimated, pending sea-trial tuning)
* **Surge**: `xU = 8`, `xUU = 18` → max speed `1.80 m/s` at `72.8 N` total thrust (verified in Gazebo).
* **Heave / Roll / Pitch**: ~30% of critical damping ($k_{\text{heave}} = 10.7\text{ kN/m}$, $k_{\text{roll}} = 392\text{ N}\cdot\text{m/rad}$, $k_{\text{pitch}} = 1928\text{ N}\cdot\text{m/rad}$): `zW = 536`, `kP = 31`, `kPP = 20`, `mQ = 110`, `mQQ = 60`.
* **Yaw**: `nR = 5`, `nRR = 7` → `0.72 rad/s` under differential thrust (`+20 N` left / `−20 N` right, verified in Gazebo).
* **Natural Periods** (approx. with added mass): Heave `0.53 s`, Roll `0.84 s`, Pitch `0.60 s`.
* **Added Mass Terms (`xDotU`, etc.)**: Set to `0`. Because the plugin feeds back measured acceleration, large values cause divergence within the first `0.1 s` (confirmed).

---

## Actuators & Sensors

### Thrusters (Blue Robotics T200 @ 12 V)
* **Forward Thrust**: `3.71 kgf` (`36.4 N`) | **Reverse Thrust**: `2.92 kgf` (`28.6 N`)
* **Specs**: `3075 rpm`, `76.2 mm` propeller → $C_t = 0.0104$.
* **Command Input**: Force in Newtons (`N`).

### Cameras (Lens Front Center)
* **Front Stereo**: `(772, ±125, 850.3) mm`, pitch `5°` down, HFOV `90°`, `1920×1080`, baseline `250 mm`.
* **Side (Left & Right)**: `(695, ±152, 850.5) mm`, yaw `±90°`, pitch `10°` down, HFOV `120°`, `1920×1080`.
* *Note*: Gazebo cameras natively use global shutter and synchronized capture; HDR and lens distortion are not modeled.

### Lighting
* **Spotlight**: Lens at `(804.8, 0, 949.8) mm`, pitched `6°` down. Default beam angle `60°` (assumed flood-type; angles > 42° illuminate the bow and roof).
* **Color**: Fixed via launch/xacro argument. To change color dynamically at runtime (replacing the physical 16-color remote), use the `/world/<world>/light_config` service.

---

## Verification Status

### Verified
* Xacro expansion, `check_urdf`, and `gz sdf -p` conversion (Gazebo Harmonic, `sdformat 14`).
* Tested in a calm-water world on Gazebo Harmonic (`gz-sim 8.10`) with locally built VRX plugins:
  * Equilibrium draft and trim.
  * Roll recovery from 15° initial heel (converges within ~2 cycles).
  * Max forward speed (`1.80 m/s`) and differential turning rate (`0.72 rad/s`).
  * ROS 2 bridge (`thrust` command → `odom` velocity) and battery topic.

### Not Yet Verified
* Full execution in the VRX `sydney_regatta` world.
* Camera rendering output (tested in a headless environment).
* IMU and GNSS sensor outputs (systems were not loaded in the minimal test world; included in standard VRX worlds).

---

## TODO
- [ ] Update `urdf/dangpo_inertials.xacro` with measured weights of the hull, light, and control box.
- [ ] Finalize camera model specs (resolution, FOV, distortion).
- [ ] Tune hydrodynamic damping coefficients via sea trials (free roll decay, stopping distance, turning circle).

---

## Usage

**Visualize in RViz (WSL / ROS 2):**
```bash
ros2 launch dangpo_description display.launch.py

```

**Launch in VRX / Gazebo:**

```bash
ros2 launch dangpo_description vrx.launch.py rviz:=true cam_width:=960 cam_height:=540

```

**Send Thruster Commands (`std_msgs/msg/Float64`, range `−28.6` to `+36.4` N):**

* Left thruster: `/dangpo/thrusters/left/thrust`
* Right thruster: `/dangpo/thrusters/right/thrust`

```

```
