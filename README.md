# GaryPilot: Rivian R1T & R1S (`GaryPilot`)

A personal [sunnypilot](https://github.com/sunnypilot/sunnypilot)-based **Openpilot 1.0** fork for the **Rivian R1T & R1S**. It combines:

* **sunnypilot `v2026.003.000` (Openpilot 1.0)**: always-on Autospeed longitudinal control, `InitialCruiseSpeedKph`, `raylib_nb` UI, nanobind `msgq`, and dual-copy redundant Panda safety.
* **xnor-tech [`rx-master`](https://github.com/xnor-tech/openpilot/tree/rx-master)**: angle-based lateral control through the angle harness, VIN-aware R1S (3.08 m) vs. R1T (3.45 m) geometry, wheelbase off-tracking compensation, crawl-speed lateral smoothing, ACM engagement guard & cancel spoofing, and Comma 4 angle/torque lateral-mode HUD tint.
* **AdventurePilot [`stg-a`](https://github.com/AdventurePilotDev/openpilot/tree/stg-a)** gear-stalk MADS semantics: an upward stalk flick toggles or disengages lateral control, and lateral control disengages in Park and Reverse. Includes the matching panda safety support.

> [!WARNING]
> **This is alpha-quality research software, not a product.** It modifies lateral control and panda safety firmware.
> You are responsible for complying with local laws and for driving attentively at all times. No warranty, expressed or implied.

## Status

| Area | State |
|---|---|
| Base | `sunnypilot/sunnypilot` `staging` (`v2026.003.000` / Openpilot 1.0, `09abaafb52`) + `xnor-tech/openpilot` `rx-master` (`6ed38582f9`) |
| Fork infrastructure (docs, commit conventions, CI) | ✅ |
| Gear-stalk MADS parity (panda safety + Python) | ✅ |
| VIN-Aware R1S/R1T Geometry & Wheelbase Off-Tracking Compensation | ✅ |
| Comma 4 Angle/Torque Lateral-Mode HUD Tint & Outrun Screensaver | ✅ |
| GaryPilot Longitudinal Control (hardware-gated on `0x131a`, Openpilot 1.0 Autospeed & Initial Max Speed) | ✅ |
| Rivian Vehicle Tab (7-Card Diagnostics, TSR, Regen Blending, & Customization) + Comma 4 `Settings → rivian` Panel | ✅ |
| Safety Gate (Dual-Copy Safety, MISRA C:2012, 100% Line & Branch Coverage, 100% Mutation Kill Rate) | ✅ |
| Releases | Released! See [`FORK_CHANGELOG.md`](FORK_CHANGELOG.md) |

## Integration, Behavior & Safety Matrix

The table below summarizes GaryPilot's integration with the Rivian R1 platform, detailing system behavior, driver interaction, safety thresholds, and direct source code references:

| Integration Area & Driver Question | System Behavior & Driver Experience | Safety Limits & Thresholds | Source Code Reference |
|---|---|---|---|
| **Regen vs. Friction Braking & Blending**<br>_Does the system use one-pedal regen or physical brake pads?_ | Emulates Rivian Autonomous Control Module (ACM). Sends unified acceleration request `0x160` (`ACM_longitudinalRequest`) to Rivian's **VDM** (Vehicle Dynamics Module) and reports the shaped acceleration in `actuatorsOutput.accel`. Optional **Regen & Brake Blending Control** (`RivianRegenBlendingControl`, on by default) monitors Bosch iBooster force-blending (`ESPiB3`), hydraulic brake torque (`ESP_BrkTrq`), live VDM regen limits (`VDM_Torque_Front/Rear`), and Drag Torque Control (`ESP_Dtc_Active`) to smooth comfort-band deceleration transitions and cushion regen slip. Brake lights automatically trigger over $\approx 0.13\text{g}$. | **Panda Safety Limits:**<br>Max accel: $+2.0\text{ m/s}^2$<br>Min accel: $-3.5\text{ m/s}^2$<br>Urgent/emergency braking ($\le -1.5\text{ m/s}^2$), standstill hold/launch, and direct post-urgent release ($\ge 0.0\text{ m/s}^2$) bypass shaping; upward comfort release never starts below $-1.5\text{ m/s}^2$. Factory AEB (`ACM_AebRequest`) immediately overrides openpilot. | [`longitudinal_ext.py`](opendbc_repo/opendbc/car/rivian/longitudinal_ext.py)<br>[`carcontroller.py`](opendbc_repo/opendbc/car/rivian/carcontroller.py)<br>[`riviancan.py`](opendbc_repo/opendbc/car/rivian/riviancan.py)<br>[`rivian.h`](opendbc_repo/opendbc/safety/modes/rivian.h) |
| **Factory Camera TSR & Severe Fault Handling**<br>_Are native speed signs and EPAS/chassis error codes used?_ | Fingerprint-gated (`0x370` `ACM_tsrCmd` on `Bus.adas` / bus 1) factory camera Traffic Sign Recognition feeds `CarStateSP.speedLimit` directly into Sunnypilot's **Speed Limit Control (SLC)** (respecting `Cluster_Unit` MPH/KPH). Severe steering/sensor faults (`EPAS_EacStatus == 4`, `EPAS_EacErrorCode` `{4, 10, 13}` when active or persisted $\ge 0.5\text{ s}$, `EPAS_SteeringFault`, `EPAS_SteeringReduced`, `H_CAN_EPSS_ToiFlt`, `EPAS_StcFault`, `EPAS_InternalSasQ`, dual-ECU `EPASP/EPASS` faults, `SAS_Status`, `RCM_Status_DETECT_CRUSH`) trigger `IMMEDIATE_DISABLE` + `NO_ENTRY` and `lkasDisable`. `ESP_Esp/Abs/Tsm_Active` (`espActive`) and `ESP_Partial_Mode == ESC_Off` / `ESP_FaultLamp_*` (`espDisabled`) refuse entry (`NO_ENTRY`), `SOFT_DISABLE` openpilot (3 s), and immediately disable MADS lateral via `lkasDisable`. `ESP_EpbStatus` (`parkingBrake`) refuses entry, disables openpilot (`USER_DISABLE`), and pauses MADS; `ACM_WarnLevel` (`stockFcw`) is logged as telemetry-only. | Transient `0x110` transport codes (`7, 8, 9`) stay `steerFaultTemporary` when EAC is active so `ExternalController`'s angle-to-torque fallback recovers cleanly. Driver override (`EPAS_Hands_On_Detn_Err` = 12) remains cleanly separated (`steeringDisengage`). Optional CAN messages use `ignore_alive` so absent messages never trigger `canError`. | [`carstate.py`](opendbc_repo/opendbc/car/rivian/carstate.py)<br>[`carstate_ext.py`](opendbc_repo/opendbc/sunnypilot/car/rivian/carstate_ext.py)<br>[`car_specific.py`](openpilot/sunnypilot/selfdrive/car/car_specific.py)<br>[`values.py`](opendbc_repo/opendbc/car/rivian/values.py) |
| **Follow Distance Control**<br>_Does follow distance adjust via the Rivian steering wheel?_ | Scrolling the right steering wheel thumbwheel (`RightButton_Scroll`) emits `gapAdjustCruise` to cycle openpilot's `LongitudinalPersonality` via decrement: **Standard (1)** $\rightarrow$ **Aggressive (0)** $\rightarrow$ **Relaxed (2)**. Accompanied by on-screen chevron update and confirmation chime. | Software debounced against rapid misfires. Default initial personality is Standard (1). | [`carstate_ext.py`](opendbc_repo/opendbc/sunnypilot/car/rivian/carstate_ext.py)<br>[`selfdrived.py`](openpilot/selfdrive/selfdrived/selfdrived.py#L518-L524) |
| **ACC Set Speed & Initial Max Speed**<br>_How are cruise speed steps and low-speed engagement handled?_ | Single click Left/Right on the right thumbpad steps set speed by $\pm 1\text{ mph}$ ($\pm 1\text{ km/h}$) by default, or configurable to $\pm 5\text{ mph}$ ($\pm 5\text{ km/h}$) via **Settings $\rightarrow$ Vehicle $\rightarrow$ Thumbpad Speed Click Step**. Long press/hold steps by $\pm 5\text{ mph}$ ($\pm 10\text{ km/h}$). Flicking the gear stalk down immediately raises set speed to match current speed if driving faster than set speed (never decreases). Engaging at low speed or standstill uses Openpilot 1.0's **Initial Max Speed** (`InitialCruiseSpeedKph`, configurable in Toggles / Driving) as the engagement floor. | Cruise speed strictly clamped to $[20\text{ mph}, 85\text{ mph}]$ ($[32\text{ km/h}, 137\text{ km/h}]$). | [`carstate_ext.py`](opendbc_repo/opendbc/sunnypilot/car/rivian/carstate_ext.py)<br>[`toggles.py`](openpilot/selfdrive/ui/layouts/settings/toggles.py)<br>[`driving.py`](openpilot/selfdrive/ui/mici/layouts/settings/driving.py)<br>[`rivian.py`](openpilot/selfdrive/ui/sunnypilot/layouts/settings/vehicle/brands/rivian.py) |
| **Native Radar & Sensor Fusion**<br>_Does openpilot blend Rivian native radar readings for ACC?_ | Reads 32 object tracking channels (`RADAR_TRACK_500` through `51f`) from Rivian's front millimeter-wave radar on `Bus.radar`. Filters stationary road clutter (guardrails) and fuses radar distance/velocity with vision model leads in `radard.py` for all-weather lead tracking. | Lead Kalman filter tracks distance (`dRel`) and closing rate (`vRel`). Vision model vetoes false positives from overhead bridges. | [`interface.py`](opendbc_repo/opendbc/car/rivian/interface.py#L54-L58)<br>[`radar_interface.py`](opendbc_repo/opendbc/car/rivian/radar_interface.py#L49-L73)<br>[`radard.py`](openpilot/selfdrive/controls/radard.py#L157-L182) |
| **Blind Spot Detection (BSM)**<br>_Are native Rivian blind spot sensors used for lane changes?_ | Ingests corner radar status (`BSM_BlindSpotIndicator_Fwd` / `0x1350`). When `AutoLaneChangeBsmDelay` is active, automated lane changes pause and wait while adjacent vehicles are detected until clear. Screen borders glow amber/red to mirror side mirrors. | Prevents lane change initiation if `leftBlindspot` or `rightBlindspot` is true. Inhibits low-speed turn assist into occupied paths. | [`carstate_ext.py`](opendbc_repo/opendbc/sunnypilot/car/rivian/carstate_ext.py)<br>[`desire_helper.py`](openpilot/selfdrive/controls/lib/desire_helper.py#L67-L78)<br>[`blind_spot_indicators.py`](openpilot/selfdrive/ui/sunnypilot/onroad/blind_spot_indicators.py) |
| **Openpilot 1.0 Autospeed & Stop Signs / Traffic Lights**<br>_How does longitudinal handle red lights, stop signs, and curves?_ | Openpilot 1.0 retires Experimental Mode and DEC in favor of unified, always-on **Autospeed** whenever GaryPilot Longitudinal Control is enabled. The vision model continuously predicts stopping trajectories for stop signs, red lights, and turns while respecting your set speed as a maximum. Because there are no hard CAN failsafes for stop signs, the driver must always actively supervise intersections and be prepared to brake manually. | Factory Bosch ESP AEB remains active as an emergency safety net via Direct ESP AEB Safety Guard. Turning off **Disengage on Accelerator** allows overriding through intersections without dropping cruise engagement. | [`longitudinal_planner.py`](openpilot/selfdrive/controls/lib/longitudinal_planner.py)<br>[`modeld.py`](openpilot/sunnypilot/modeld_v2/modeld.py)<br>[`mads.py`](opendbc_repo/opendbc/sunnypilot/car/rivian/mads.py) |
| **VIN Geometry & Wheelbase Off-Tracking Compensation**<br>_Does GaryPilot distinguish R1S from R1T and prevent rear-wheel curb cut-in?_ | Automatically detects R1S (`3.08 m`) vs. R1T (`3.45 m`) from VIN position 4 before controller construction while keeping the Panda safety vehicle model locked to `3.08 m`. Optional **Wheelbase Compensation** (`OfftrackCompensationEnabled` / `OfftrackCompensationGain`, default `0.5`) widens turns geometrically to reduce rear-wheel cut-in on tight turns, paired with speed-scheduled crawl-speed lateral smoothing (`LAT_SMOOTH_BP = [2.0, 8.0] m/s`). | Panda safety model remains locked to `3.08 m` (`get_safety_CP()`). Off-tracking compensation is off by default and strictly preserves `clip_curvature` limits. | [`values.py`](opendbc_repo/opendbc/car/rivian/values.py)<br>[`offtrack.py`](openpilot/sunnypilot/selfdrive/controls/lib/offtrack.py)<br>[`modeld_base.py`](openpilot/sunnypilot/modeld_v2/modeld_base.py)<br>[`steering.py`](openpilot/selfdrive/ui/sunnypilot/layouts/settings/steering.py) |
| **Comma 4 Lateral Mode HUD Tint**<br>_How do I see whether Rivian is steering via angle or cooperative torque?_ | On Comma 4 (`mici`), the onroad steering wheel icon smoothly tints **green** when actively steering on the angle channel (`0x110`) and **blue** during cooperative torque override/handoff (`0x120`), while preserving the orange critical warning state. | Uses 10-frame zero-torque hold (`ZERO_TORQUE_HOLD`) to avoid flicker on torque zero crossings. | [`lateral_mode.py`](openpilot/selfdrive/ui/sunnypilot/onroad/lateral_mode.py)<br>[`hud_renderer.py`](openpilot/selfdrive/ui/mici/onroad/hud_renderer.py) |
| **Accelerator Override & Resumption**<br>_What happens when pressing the gas pedal while engaged?_ | Pressing the accelerator allows the driver to manually override openpilot speed commands. When **Disengage on Accelerator** is turned **OFF**, releasing the accelerator returns the vehicle smoothly to the set speed without cancelling cruise or dropping MADS lateral steering. When turned **ON**, pressing the accelerator disengages cruise control. | Acceleration is strictly controlled by driver foot; openpilot resumes command only once driver lifts off below or at target set speed. | [`carcontroller.py`](opendbc_repo/opendbc/car/rivian/carcontroller.py#L55)<br>[`selfdrived.py`](openpilot/selfdrive/selfdrived/selfdrived.py)<br>[`controls.yaml`](openpilot/sunnypilot/sunnylink/settings_ui_src/pages/controls.yaml) |
| **Driving Model (WMI V12)**<br>_Can WMI V12 run on Comma 4 with these features?_ | Fully supported under `tinygrad` runner. Runs at native 20Hz (`is20hz: true`) with Generation 12 world model dynamics. Emits standard 33-point trajectory consumed identically by Autospeed and Vision Turn Speed. | Hardware load on Comma 4 NPU remains under 60% with zero dropped frames. | [`split_model_constants.py`](openpilot/sunnypilot/models/split_model_constants.py#L8-L25)<br>[`modeld.py`](openpilot/sunnypilot/modeld_v2/modeld.py#L173-L179) |
| **Smart Cruise & Curve Slowdown**<br>_How do vision and map-based turn speeds operate?_ | Vision curve slowdown uses path predictions from the driving model; Map curve slowdown queries local OpenStreetMap geometry (`OsmLocal`) to preemptively brake before tight highway ramps or sharp turns. Slowdown sensitivity and target speed margins are adjustable in settings. | Blended smoothly through longitudinal planner acceleration limits. Speeds offset by configurable margin (+5 mph). | [`settings_ui.json`](openpilot/sunnypilot/sunnylink/settings_ui.json)<br>[`cruise.yaml`](openpilot/sunnypilot/sunnylink/settings_ui_src/pages/cruise.yaml#L213-L270) |
| **Stalk Gestures & MADS State**<br>_How do gear stalk controls manage lateral and longitudinal?_ | **UP_1**: When ACC is off, toggles MADS lateral steering (Mode B) on a **clean tap-release** (`1 → 0` within 400 ms / 20 frames of `VDM_AdasSts`) while in Drive. When ACC is engaged, configurable via **Settings $\rightarrow$ Vehicle $\rightarrow$ Stalk UP_1 Tap Action** (or Comma 4 **Settings → rivian → stalk up_1 action**): *MADS Toggle* (B5b, default), *Cancel ACC* (factory Rivian behavior), or *Disengage All* (simultaneous lateral & longitudinal).<br>**UP_2**: Full disengage of lateral and longitudinal. A multi-frame Drive→Reverse sweep through UP_1 into UP_2 (and any UP_1 hold longer than 400 ms, e.g. a shift into Neutral) never toggles MADS.<br>**Park / Reverse / Neutral**: Disengage controls (two-frame `lkasDisable` so MADS never traps in `paused`); Park also triggers immediate Offroad mode. | UP_1 fires only on release within 20 frames (400 ms at 50 Hz) with `VDM_Prndl_Status == Drive` and `VDM_Prndl_Request ∈ {No_Req, Drive}` (enforced in both panda safety and Python); with ACC off and `gasPressed` below 2.5 m/s the Python side also suppresses UP_1 (low-speed Drive→Reverse quick-shift guard). UP_2 MADS button press is inhibited in panda safety; full disengage latching and Park/Reverse/Neutral transitions are enforced in car_specific.py (including while holding brake in `PAUSE` mode). No steering actuation permitted outside Drive. | [`carstate_ext.py`](opendbc_repo/opendbc/sunnypilot/car/rivian/carstate_ext.py)<br>[`rivian.h`](opendbc_repo/opendbc/safety/modes/rivian.h)<br>[`car_specific.py`](openpilot/sunnypilot/selfdrive/car/car_specific.py)<br>[`rivian.py`](openpilot/selfdrive/ui/sunnypilot/mici/layouts/rivian.py) |
| **Steering Limits & Overrides**<br>_What are the physical and panda safety limits for steering?_ | Dual-channel control (angle commands + cooperative torque). Steering angle clamped to 500°. Torque limited to 350 counts ($\le 9\text{ m/s}$) stepping down to 250 counts ($\ge 17\text{ m/s}$). Driver override sensitivity is driver-tunable via **Settings $\rightarrow$ Vehicle $\rightarrow$ Driver Override Sensitivity** or Comma 4 **Settings → rivian → steering firmness** (*Light*: 60 allowance / 0.65 Nm pressed / 2.0 Nm torsion; *Standard* (default): 80 / 0.85 Nm / 2.5 Nm; *Firm*: 100 / 1.00 Nm / 3.0 Nm, never exceeding the panda safety limit of 100 and preserving seamless angle-to-torque handoff). Angle rate limit allows up to $3.5^\circ/\text{frame}$ ($350^\circ/\text{s}$) at low speeds for responsive 90° turns/roundabouts, while high-speed angle rate is mathematically bounded to $\approx 16^\circ/\text{s}$ ($\le 0.16^\circ/\text{frame}$) by lateral jerk vehicle model limits. Speed-dependent torque-to-angle handoff permits up to $60^\circ$ at low speeds ($0\text{ m/s}$), $45^\circ$ at $12.4\text{ mph}$, and $25^\circ$ at $\ge 28\text{ mph}$ (strictly capped by ISO lateral acceleration envelope, $16.7^\circ$ at $65\text{ mph}$). EPAS driver override detection instantly disengages with audio chime. | **Panda Safety Limits:**<br>Max rate up: 3 / frame<br>Max rate down: 5 / frame<br>Max real-time delta: 125<br>Driver torque allowance: 100 max | [`rivian.h`](opendbc_repo/opendbc/safety/modes/rivian.h)<br>[`carstate.py`](opendbc_repo/opendbc/car/rivian/carstate.py)<br>[`ext_controller.py`](opendbc_repo/opendbc/car/rivian/ext_controller.py)<br>[`values.py`](opendbc_repo/opendbc/car/rivian/values.py#L145-L150)<br>[`rivian.py`](openpilot/selfdrive/ui/sunnypilot/layouts/settings/vehicle/brands/rivian.py) |
| **Hardware & Harness Diagnostics**<br>_How do I verify the angle harness, wheelbase, and longitudinal hardware?_ | Dedicated **Settings $\rightarrow$ Vehicle $\rightarrow$ Rivian** tab (and Comma 4 **Settings → rivian** summary card) displays 7 real-time diagnostics: Lateral Angle Harness (`0x1310`), Longitudinal Upgrade / XNOR XTREME (`0x131a`), Vehicle Model & Wheelbase (`R1S — 3.08m` / `R1T — 3.45m`), Platform Generation (`0x321`), Front Radar (32 Tracks), Corner Radar BSM (`0x1350`), and Factory Camera TSR (`0x370`). Emits summary telemetry (including BSM and TSR) via `RivianHarnessStatus`. | Live updates run at 1Hz in UI and on `card.py` startup; controls customization is disabled during active drives (`not_engaged` gate) for on-road safety. | [`rivian.py`](openpilot/selfdrive/ui/sunnypilot/layouts/settings/vehicle/brands/rivian.py)<br>[`helpers.py`](openpilot/selfdrive/car/helpers.py)<br>[`vehicle.yaml`](openpilot/sunnypilot/sunnylink/settings_ui_src/pages/vehicle.yaml) |
| **Configuration Architecture**<br>_Where are settings managed, and are there conflicting toggles?_ | Streamlined control under **Toggles / Driving $\rightarrow$ GaryPilot Longitudinal Control** (disabled by default, strictly requiring hardware check `0x131a` on bus 1) with safety confirmation modal, alongside Openpilot 1.0 **Initial Max Speed**. Dedicated **Settings $\rightarrow$ Vehicle $\rightarrow$ Rivian** tab (Comma 3X) and **Settings → rivian** panel (Comma 4: firmness, stalk UP_1, MADS, MADS on brake, thumbpad step, regen blending, wheelbase compensation/gain, diagnostics) host live Hardware & Harness Diagnostics and controls customization, while **Steering** hosts **Wheelbase Compensation**. | Persistent parameters: `AlphaLongitudinalEnabled` (defaults to `"0"` / disabled) and `InitialCruiseSpeedKph`. Fork preferences stored via atomic `VIRTUAL_PARAMS` (`RivianHarnessStatus`, `RivianStalkUp1Action`, `RivianSpeedClickStep`, `RivianSteerOverrideSensitivity`, `RivianRegenBlendingControl`, `OfftrackCompensationEnabled`, `OfftrackCompensationGain`). | [`toggles.py`](openpilot/selfdrive/ui/layouts/settings/toggles.py)<br>[`driving.py`](openpilot/selfdrive/ui/mici/layouts/settings/driving.py)<br>[`rivian.py`](openpilot/selfdrive/ui/sunnypilot/layouts/settings/vehicle/brands/rivian.py)<br>[`params.py`](openpilot/common/params.py) |
| **Automated Safety Gate & Invariants**<br>_How are safety, code quality, and branch invariants verified?_ | Every push and pull request runs automated CI: UBSan + dual-copy safety tests, 100% Panda safety line & branch coverage, MISRA C:2012 (0 violations), 100% mutation kill rate (0 survivors), reproducible `panda_h7`/`body_h7` firmware verification, and prebuilt branch invariants. | Strict 6-job gate in `fork-ci.yml`. Conventional commit headers enforced up to 120 characters via `.githooks/commit-msg`. | [`fork-ci.yml`](.github/workflows/fork-ci.yml)<br>[`safety_tests.sh`](fork/scripts/safety_tests.sh)<br>[`check_invariants.sh`](fork/scripts/check_invariants.sh)<br>[`test_misra.sh`](opendbc_repo/opendbc/safety/tests/misra/test_misra.sh)<br>[`mutation.py`](opendbc_repo/opendbc/safety/tests/mutation.py) |
| **Updates & Remote Management**<br>_Does Comma 4 auto-update, and can it be rebooted remotely?_ | Devices automatically pull updates from branch `GaryPilot` when parked/offroad on Wi-Fi. Can be rebooted remotely via SSH (`sudo reboot`), web dashboard, or on-device UI. | SSH disabled by default for vehicle security (`SshEnabled: false`). Updates stage safely before prompting reboot. | [`updated.py`](openpilot/system/updated/updated.py)<br>[`hardwared.py`](openpilot/system/hardware/hardwared.py) |



## Installation

Supported hardware: **comma 3X** and **comma four**, in a Rivian R1T/R1S with the angle harness.

### New Install or Clean Reinstall
1. On the device: **Settings → Software → Uninstall** *(uninstalls driving software; does not factory-reset AGNOS or Wi-Fi)*.
2. The device reboots into the setup screen. Choose **Custom Software** and enter either:
   * **Full URL**:
     ```text
     https://installer.comma.ai/caleb-collar/GaryPilot
     ```
   * **Shorthand**:
     ```text
     caleb-collar/GaryPilot
     ```
   > [!IMPORTANT]
   > The branch name **`GaryPilot`** is case-sensitive in git. Ensure both `G` and `P` are capitalized.

3. On first boot the panda is reflashed with this branch's firmware automatically.

### Switching from an Existing Fork or Prior Branch
If your Comma was already running a previous branch or another fork pointing to `caleb-collar/openpilot`:
* **Via On-Device UI (Fastest):**
  1. Open **Settings → Software → Select a branch**.
  2. Select **`GaryPilot`**.
  3. Tap **Check for Updates** (or wait for the download to finish).
  4. Tap **Reboot** when prompted.
* **Via SSH:**
  ```bash
  ssh comma@<device-ip>
  cd /data/openpilot
  git remote set-url origin https://github.com/caleb-collar/openpilot.git
  git fetch origin GaryPilot
  git checkout -B GaryPilot origin/GaryPilot
  git submodule sync
  git submodule update --init --recursive
  touch prebuilt
  sudo rm -rf /data/safe_staging/*
  sudo reboot
  ```

**Rollback:** repeat the steps with `xnor-tech/rx-dev` (`https://installer.comma.ai/xnor-tech/rx-dev`). The panda firmware is restored automatically.

> [!IMPORTANT]
> Installed devices auto-update from `GaryPilot`. Only verified changes are promoted to that branch.

## Repository Layout & Remotes

This branch is rooted on sunnypilot's **prebuilt** `staging` tree (`v2026.003.000` / Openpilot 1.0). Libraries are vendored rather than submodules
(`opendbc_repo/`, `panda/`, `msgq_repo/`, …), and compiled aarch64 binaries are committed so the device skips the build.

| Remote | Repository | Purpose |
|---|---|---|
| `origin` | `caleb-collar/openpilot` | This fork |
| `sunnypilot` | `sunnypilot/sunnypilot` | Prebuilt base (`staging` / Openpilot 1.0). Push disabled |
| `xnor` | `xnor-tech/openpilot` | Rivian angle & wheelbase reference (`rx-master`). Push disabled |
| `adventure` | `AdventurePilotDev/openpilot` | Feature reference (`stg-a`). Push disabled |

Key Rivian code:
* `opendbc_repo/opendbc/car/rivian/`: car state, controller, xnor angle smoothing (`ext_controller.py`)
* `opendbc_repo/opendbc/sunnypilot/car/rivian/`: stalk parsing, MADS car controller
* `opendbc_repo/opendbc/safety/modes/rivian.h`: panda safety mode
* `openpilot/sunnypilot/selfdrive/car/car_specific.py`, `openpilot/sunnypilot/mads/`: MADS event handling

## Development

```bash
git config core.hooksPath .githooks   # Conventional Commits hook
```

* **Commits:** [Conventional Commits](https://www.conventionalcommits.org/), enforced locally and in CI. See [`CONTRIBUTING.md`](CONTRIBUTING.md).
* **Checks:** [`fork/`](fork/README.md) holds the sudo-free safety gate (tests, 100% coverage, MISRA, mutation), a reproducible panda firmware build and verify step, and the prebuilt-branch invariant checks. CI runs the same scripts.
* **Changelog:** [Keep a Changelog](https://keepachangelog.com/) in [`FORK_CHANGELOG.md`](FORK_CHANGELOG.md). The root `CHANGELOG.md` is upstream sunnypilot's. The device parses it for release notes, so leave it untouched.
* **Plan, constraints, verification matrix, upstream resync workflow:** [`INTEGRATION_PLAN.md`](INTEGRATION_PLAN.md).

## Credits

* [comma.ai openpilot](https://github.com/commaai/openpilot): the foundation
* [sunnypilot](https://github.com/sunnypilot/sunnypilot): MADS and the fork this builds on
* [xnor-tech](https://github.com/xnor-tech/openpilot): Rivian angle harness support and steering smoothing
* [AdventurePilot](https://github.com/AdventurePilotDev/openpilot): Rivian gear-stalk MADS design
* [lukasloetkolben](https://github.com/lukasloetkolben): original Rivian R1S/R1T port

## User Data

By default, openpilot/sunnypilot uploads driving data to comma servers. You can access your data through [comma connect](https://connect.comma.ai/). You are free to disable data collection.

openpilot logs the road-facing camera, CAN, GPS, IMU, magnetometer, thermal sensors, crashes, and operating system logs.
The driver-facing camera and microphone are only logged if you explicitly opt in in settings.

By using this software, you understand that use of this software or its related services will generate certain types of user data, which may be logged and stored at the sole discretion of comma. By accepting this agreement, you grant an irrevocable, perpetual, worldwide right to comma for the use of this data.

## Licensing

This fork is released under the [MIT License](LICENSE), like sunnypilot and openpilot, from which it derives. The original openpilot license notice, including comma.ai's indemnification and alpha software disclaimer, is reproduced below as required:

> openpilot is released under the MIT license. Some parts of the software are released under other licenses as specified.
>
> Any user of this software shall indemnify and hold harmless Comma.ai, Inc. and its directors, officers, employees, agents, stockholders, affiliates, subcontractors and customers from and against all allegations, claims, actions, suits, demands, damages, liabilities, obligations, losses, settlements, judgments, costs and expenses (including without limitation attorneys' fees and costs) which arise out of, relate to or result from any use of this software by user.
>
> **THIS IS ALPHA QUALITY SOFTWARE FOR RESEARCH PURPOSES ONLY. THIS IS NOT A PRODUCT.
> YOU ARE RESPONSIBLE FOR COMPLYING WITH LOCAL LAWS AND REGULATIONS.
> NO WARRANTY EXPRESSED OR IMPLIED.**

For full license terms, see the [`LICENSE`](LICENSE) and [`LICENSE.md`](LICENSE.md) files.

## Trademark & Legal Disclaimers

* **Rivian®**, **R1T®**, and **R1S®** are registered trademarks of their respective owners, **RIVIAN AUTOMOTIVE, LLC** and **RIVIAN AUTOMOTIVE, INC.**
* Rivian is a registered trademark of its respective owner. This project is independent and has no official affiliation with the manufacturer.
* **No Endorsement or Affiliation:** This project is an independent, community-driven open-source research fork. It is not affiliated with, endorsed by, sponsored by, or certified by Rivian Automotive, LLC, Rivian Automotive, Inc., or any of their affiliates.
* **No License or Credit Taken:** We do not claim any ownership, rights, or license to Rivian's trademarks, trade dress, or logos, nor do we take credit for or license Rivian's logo or intellectual property. Any references to Rivian vehicle makes or models are used strictly for vehicle identification, technical compatibility, and nominative fair use.
* **Exclusion of Visual Assets:** As stated in the [`LICENSE`](LICENSE) and [`LICENSE.md`](LICENSE.md) files, the MIT license applies solely to source code files. Visual assets and UI themes are excluded from this license.

